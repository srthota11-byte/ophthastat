# Bayesian models of Phase 3: data for Stan, sampling and diagnostics.
# docs/PHASE_3_SPECIFICATION.md defines the models, priors and rules.

core_parameters <- c("level", "rate", "tau_patient[1]", "tau_patient[2]", "tau_eye[1]", "tau_eye[2]", "rho_patient", "rho_eye", "sigma")

#' Each eye's least-squares line, which with its residual sum of squares is sufficient for M3 and M4
#' @param exams patient_id, eye_id, t, y. Every eye needs two different times.
eye_lines <- function(exams) {
  exams <- exams[order(exams$patient_id, exams$eye_id, exams$t), ]
  id <- match(exams$eye_id, unique(exams$eye_id))
  total <- function(x) as.numeric(rowsum(x, id))
  n <- total(rep(1, nrow(exams)))
  mean_t <- total(exams$t) / n
  mean_y <- total(exams$y) / n
  dt <- exams$t - mean_t[id]
  dy <- exams$y - mean_y[id]
  sxx <- total(dt^2)
  if (any(sxx <= 0)) stop("an eye has fewer than two exam times", call. = FALSE)
  slope <- total(dt * dy) / sxx
  first <- !duplicated(id)
  data.frame(
    patient_id = as.character(exams$patient_id[first]), eye_id = as.character(exams$eye_id[first]), n = n,
    a_hat = mean_y - slope * mean_t, s_hat = slope, rss = total((dy - slope[id] * dt)^2),
    c11 = 1 / n + mean_t^2 / sxx, c12 = -mean_t / sxx, c22 = 1 / sxx
  )
}

# Positions of each patient's one or two eyes.
eye_index <- function(patient_id) {
  rows <- split(seq_along(patient_id), factor(patient_id, unique(patient_id)))
  if (any(lengths(rows) > 2)) stop("a patient has more than two eyes", call. = FALSE)
  none <- length(patient_id) + 1L
  list(
    eye1 = as.array(vapply(rows, `[`, 1L, 1L, USE.NAMES = FALSE)),
    eye2 = as.array(vapply(rows, function(r) if (length(r) > 1) r[2] else none, 1L, USE.NAMES = FALSE))
  )
}

#' Priors as plain numbers
#' @param settings The contents of config/bayesian_models.yaml.
#' @param change Named multipliers or replacements from a sensitivity condition.
prior_values <- function(settings, change = list()) {
  p <- settings$priors
  out <- list(
    level_mean = p$level$mean, level_sd = p$level$sd, rate_mean = p$slope$mean, rate_sd = p$slope$sd,
    intercept_sd_scale = p$intercept_sd$scale, slope_sd_scale = p$slope_sd$scale, skew_scale = p$skew$scale,
    sigma_scale = p$residual_sd$scale, correlation_shape = p$correlation$shape, learning_scale = p$learning$scale,
    level_noise_scale = p$level_noise$scale, visit_scale = p$visit_sd$scale
  )
  for (name in names(change$multiply)) {
    if (is.null(out[[name]])) stop("unknown prior: ", name, call. = FALSE)
    out[[name]] <- out[[name]] * change$multiply[[name]]
  }
  for (name in names(change$set)) {
    if (is.null(out[[name]])) stop("unknown prior: ", name, call. = FALSE)
    out[[name]] <- change$set[[name]]
  }
  out
}

#' Data for core.stan
#' @param lines From eye_lines().
#' @param x Eye-level covariates (matrix without the constant), or NULL.
#' @param x_prior Prior SDs of the covariates' effects on level and slope.
core_data <- function(lines, skewed, priors, x = NULL, x_prior = NULL, use_data = TRUE) {
  k <- 1 + if (is.null(x)) 0 else ncol(x)
  wide <- c("level_mean", "level_sd", "rate_mean", "rate_sd")
  scales <- c("intercept_sd_scale", "slope_sd_scale", "skew_scale", "sigma_scale", "correlation_shape")
  c(
    list(
      K = k, E = nrow(lines), P = length(unique(lines$patient_id)), X = cbind(rep(1, nrow(lines)), x),
      rss = sum(lines$rss), rss_df = as.integer(sum(lines$n) - 2 * nrow(lines)), skewed = as.integer(skewed),
      use_data = as.integer(use_data),
      level_mean = as.array(c(priors$level_mean, rep(0, k - 1))), level_sd = as.array(c(priors$level_sd, x_prior$level_sd)),
      rate_mean = as.array(c(priors$rate_mean, rep(0, k - 1))), rate_sd = as.array(c(priors$rate_sd, x_prior$rate_sd))
    ),
    lapply(as.list(lines[c("a_hat", "s_hat", "c11", "c12", "c22")]), as.array), eye_index(lines$patient_id), priors[scales]
  )
}

# Same-day exams of a patient's two eyes, matched by recorded age.
same_day_pairs <- function(exams, tolerance) {
  rows <- split(seq_len(nrow(exams)), exams$patient_id)
  out <- lapply(rows, function(r) {
    eyes <- unique(exams$eye_id[r])
    if (length(eyes) < 2) return(NULL)
    a <- r[exams$eye_id[r] == eyes[1]]
    b <- r[exams$eye_id[r] == eyes[2]]
    gap <- abs(outer(exams$age_years[a], exams$age_years[b], "-"))
    hit <- which(gap <= tolerance, arr.ind = TRUE)
    hit <- hit[!duplicated(hit[, 1]) & !duplicated(hit[, 2]), , drop = FALSE]
    cbind(a[hit[, 1]], b[hit[, 2]])
  })
  out <- do.call(rbind, out)
  if (is.null(out)) matrix(0L, 0, 2) else out
}

model_flags <- function(name) {
  base <- list(skewed = 1L, learning = 0L, level_noise = 0L, heavy_tails = 0L, visit_effect = 0L)
  change <- switch(name,
    M3 = list(skewed = 0L), M4 = list(), M5 = list(learning = 1L, level_noise = 1L),
    M5_noise = list(level_noise = 1L), M5_learning = list(learning = 1L),
    M4_tails = list(heavy_tails = 1L), M4_visit = list(visit_effect = 1L),
    M5_tails = list(learning = 1L, level_noise = 1L, heavy_tails = 1L),
    M5_visit = list(learning = 1L, level_noise = 1L, visit_effect = 1L),
    stop("unknown model: ", name, call. = FALSE)
  )
  utils::modifyList(base, change)
}

#' Data for flexible.stan
flexible_data <- function(exams, name, priors, tolerance = 0.00137) {
  exams <- exams[order(exams$patient_id, exams$eye_id, exams$t), ]
  lines <- eye_lines(exams)
  eye <- match(exams$eye_id, lines$eye_id)
  flags <- model_flags(name)
  pairs <- if (flags$visit_effect) same_day_pairs(exams, tolerance) else matrix(0L, 0, 2)
  c(
    list(
      N = nrow(exams), E = nrow(lines), P = length(unique(lines$patient_id)), y = exams$y, t = exams$t,
      first = as.numeric(!duplicated(eye)), eye = eye, N_pairs = nrow(pairs), pairs = pairs,
      alone = setdiff(seq_len(nrow(exams)), as.vector(pairs)), patient = match(lines$patient_id, unique(lines$patient_id)),
      typical_level = as.numeric(rowsum(exams$y, eye)) / lines$n
    ),
    as.list(lines[c("a_hat", "s_hat", "c11", "c12", "c22")]),
    eye_index(lines$patient_id), flags, priors
  )
}

#' Data for latent.stan
latent_data <- function(exams, centred, priors) {
  exams <- exams[order(exams$patient_id, exams$eye_id, exams$t), ]
  eyes <- exams[!duplicated(exams$eye_id), ]
  keep <- c("level_mean", "level_sd", "rate_mean", "rate_sd", "intercept_sd_scale", "slope_sd_scale", "sigma_scale", "correlation_shape")
  c(list(N = nrow(exams), E = nrow(eyes), P = length(unique(eyes$patient_id)), y = exams$y, t = exams$t,
    eye = match(exams$eye_id, eyes$eye_id), patient = match(eyes$patient_id, unique(eyes$patient_id)), centred = as.integer(centred)), priors[keep])
}

#' Compile a model of the stan/ folder
#' @param build Folder for executables, outside Git.
stan_model <- function(root, name, build = file.path(root, "scratch", "stan")) {
  if (!requireNamespace("cmdstanr", quietly = TRUE)) stop("cmdstanr is not installed", call. = FALSE)
  dir.create(build, recursive = TRUE, showWarnings = FALSE)
  source <- file.path(root, "stan", paste0(name, ".stan"))
  cmdstanr::cmdstan_model(source, dir = build, include_paths = file.path(root, "stan"), quiet = TRUE)
}

# Starting values near a sensible fit, different for every chain.
starting_values <- function(data) {
  skewed <- data$skewed
  k <- if (is.null(data$K)) 1 else data$K
  jitter <- function(x) x * exp(stats::rnorm(length(x), 0, 0.2))
  one <- function(...) {
    out <- list(
      level = c(data$level_mean[1] + stats::rnorm(1), rep(0, k - 1)), rate = c(data$rate_mean[1] + 0.1 * stats::rnorm(1), rep(0, k - 1)),
      tau_patient = jitter(c(3, 0.3)), tau_eye = jitter(c(3, 0.2)), rho_patient = stats::runif(1, -0.3, 0.3),
      rho_eye = stats::runif(1, -0.3, 0.3), sigma = jitter(1.5)
    )
    if (!is.null(data$K)) for (n in c("level", "rate")) out[[n]] <- as.array(out[[n]])
    if (isTRUE(skewed == 1)) out$lambda <- as.array(jitter(0.2))
    if (isTRUE(data$learning == 1)) out$delta <- as.array(0.1 * stats::rnorm(1))
    if (isTRUE(data$level_noise == 1)) out$kappa <- 0.1 * stats::rnorm(2)
    if (isTRUE(data$heavy_tails == 1)) out$nu <- as.array(5 + stats::runif(1, 0, 5))
    if (isTRUE(data$visit_effect == 1)) out$tau_visit <- as.array(jitter(0.4))
    if (!is.null(data$typical_level)) {
      out$z_patient <- matrix(stats::rnorm(2 * data$P, 0, 0.3), data$P)
      if (skewed) out$w <- stats::rexp(data$P) + 0.05
      out$z_eye <- matrix(stats::rnorm(2 * data$E, 0, 0.3), data$E)
    }
    if (!is.null(data$centred)) {
      if (data$centred) {
        lines <- eye_lines(data.frame(patient_id = sprintf("%09d", data$patient[data$eye]), eye_id = sprintf("%09d", data$eye), t = data$t, y = data$y))
        eye <- cbind(lines$a_hat, pmax(-1.5, pmin(1.5, lines$s_hat)))
        out$b <- eye
        out$a <- rowsum(eye, data$patient) / as.numeric(table(data$patient))
      } else {
        out$a <- matrix(stats::rnorm(2 * data$P, 0, 0.3), data$P)
        out$b <- matrix(stats::rnorm(2 * data$E, 0, 0.3), data$E)
      }
    }
    out
  }
  one
}

#' Sample, and keep everything needed to judge the fit
#' @param rule chains, warmup, sampling, adapt_delta, max_treedepth.
#' @return draws (iterations x chains x variables), diagnostics, times.
sample_posterior <- function(model, data, rule, seed, variables, cores = 1L, start = NULL) {
  set.seed(seed)
  start <- if (is.null(start)) starting_values(data) else (function(f) function(...) f(data))(start)
  init <- lapply(seq_len(rule$chains), start)
  folder <- tempfile("stan-")
  dir.create(folder)
  on.exit(unlink(folder, recursive = TRUE))
  said <- character()
  started <- proc.time()[["elapsed"]]
  fit <- tryCatch(withCallingHandlers(
    model$sample(
      data = data, seed = seed, chains = rule$chains, parallel_chains = min(cores, rule$chains), init = init,
      iter_warmup = rule$warmup, iter_sampling = rule$sampling, adapt_delta = rule$adapt_delta, max_treedepth = rule$max_treedepth,
      refresh = 0, show_messages = FALSE, show_exceptions = FALSE, diagnostics = NULL, output_dir = folder
    ),
    warning = function(w) { said <<- c(said, conditionMessage(w)); invokeRestart("muffleWarning") },
    message = function(m) { said <<- c(said, conditionMessage(m)); invokeRestart("muffleMessage") }
  ), error = function(e) { said <<- c(said, paste("error:", conditionMessage(e))); NULL })
  seconds <- proc.time()[["elapsed"]] - started
  codes <- if (is.null(fit)) NA else fit$return_codes()
  if (is.null(fit) || any(codes != 0)) {
    return(list(draws = NULL, failed = TRUE, said = unique(said), seconds = seconds))
  }
  sampler <- posterior::as_draws_array(fit$sampler_diagnostics())
  times <- fit$time()$chains
  list(
    draws = posterior::as_draws_array(fit$draws(variables = variables)), sampler = sampler, failed = FALSE,
    said = unique(said), seconds = seconds, warmup_seconds = max(times$warmup), sampling_seconds = max(times$sampling),
    max_treedepth = rule$max_treedepth
  )
}

#' R-hat, effective sample sizes and Monte Carlo errors for each quantity
parameter_diagnostics <- function(draws) {
  out <- as.data.frame(posterior::summarise_draws(draws, "mean", "sd", "median",
    ~ posterior::quantile2(.x, probs = c(0.025, 0.05, 0.95, 0.975)), "rhat", "ess_bulk", "ess_tail", "mcse_mean"))
  names(out)[1] <- "quantity"
  out
}

#' One row that says whether the fit may be interpreted (plan, section 6)
fit_verdict <- function(result, rule) {
  if (result$failed) {
    return(data.frame(completed = FALSE, divergences = NA, treedepth_hits = NA, lowest_ebfmi = NA, highest_rhat = NA,
      lowest_ess_bulk = NA, lowest_ess_tail = NA, seconds = result$seconds, computation_ok = FALSE))
  }
  s <- posterior::as_draws_array(result$sampler)
  energy <- as.matrix(s[, , "energy__"][, , 1])
  ebfmi <- apply(energy, 2, function(e) mean(diff(e)^2) / stats::var(e))
  d <- parameter_diagnostics(result$draws)
  d <- d[!is.na(d$sd) & d$sd > 0, ]
  out <- data.frame(
    completed = TRUE, divergences = sum(s[, , "divergent__"]), treedepth_hits = sum(s[, , "treedepth__"] >= result$max_treedepth),
    lowest_ebfmi = min(ebfmi), highest_rhat = max(d$rhat), lowest_ess_bulk = min(d$ess_bulk), lowest_ess_tail = min(d$ess_tail),
    seconds = result$seconds
  )
  out$computation_ok <- with(out, isTRUE(divergences <= rule$maximum_divergences && highest_rhat < rule$rhat_below &&
    lowest_ess_bulk > rule$ess_above && lowest_ess_tail > rule$ess_above))
  out
}

fit_core <- function(model, exams, skewed, priors, rule, seed, cores = 1L) {
  data <- core_data(eye_lines(exams), skewed, priors)
  out <- sample_posterior(model, data, rule, seed, NULL, cores)
  out$training_patients <- unique(as.character(exams$patient_id))
  out$skewed <- skewed
  out
}

#' Peak resident memory of all Stan processes started by f, sampled five times a second
peak_memory <- function(f) {
  log <- tempfile()
  programs <- "core|flexible|latent|pointwise"
  watcher <- sprintf("while true; do ps -e -o rss=,comm= | awk '$2 ~ /^(%s)$/ {s += $1} END {print s + 0}' >> %s; sleep 0.2; done", programs, shQuote(log))
  id <- if (.Platform$OS.type == "windows") NULL else system(paste("sh -c", shQuote(paste(watcher)), "> /dev/null 2>&1 & echo $!"), intern = TRUE)
  on.exit(if (!is.null(id)) system(paste("kill", id)))
  value <- f()
  seen <- if (file.exists(log)) suppressWarnings(as.numeric(readLines(log))) else NA
  list(value = value, megabytes = max(seen, na.rm = TRUE) / 1024)
}
