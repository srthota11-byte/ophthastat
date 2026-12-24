# Checks and analyses of Phase 3 built from bayes.R, bayes_forecast.R and bayes_simulate.R.

interpreted <- function(name) {
  flags <- model_flags(name)
  c(core_parameters, if (flags$skewed) "lambda", if (flags$learning) "delta", if (flags$level_noise) "kappa",
    if (flags$heavy_tails) "nu", if (flags$visit_effect) "tau_visit", "patient_slope_sd", "total_slope_sd", if (flags$skewed) "slope_skewness")
}

is_core <- function(name) name %in% c("M3", "M4")

#' Fit one model, once more with longer chains if the rule fails (specification, section 5)
#' @param models Compiled models: list(core =, flexible =).
#' @return The last fit, with every attempt listed.
fit_checked <- function(models, exams, name, priors, settings, seed, cores = 4L, tries = 2L) {
  rule <- if (is_core(name)) settings$sampling$main else settings$sampling$flexible
  data <- if (is_core(name)) core_data(eye_lines(exams), name == "M4", priors) else flexible_data(exams, name, priors)
  model <- if (is_core(name)) models$core else models$flexible
  attempts <- list()
  for (try in seq_len(tries)) {
    fit <- sample_posterior(model, data, rule, seed + try - 1L, interpreted(name), cores)
    verdict <- fit_verdict(fit, settings$interpretation)
    attempts[[try]] <- cbind(model = name, attempt = try, warmup = rule$warmup, sampling = rule$sampling, adapt_delta = rule$adapt_delta, verdict)
    if (verdict$computation_ok) break
    rule$warmup <- 2 * rule$warmup
    rule$sampling <- 2 * rule$sampling
    rule$adapt_delta <- 0.99
  }
  fit$name <- name
  fit$attempts <- do.call(rbind, attempts)
  fit$ok <- verdict$computation_ok
  fit$training_patients <- unique(as.character(exams$patient_id))
  fit
}

# One short chain, for simulations.
fit_quick <- function(models, exams, name, priors, settings, seed) {
  data <- if (is_core(name)) core_data(eye_lines(exams), name == "M4", priors) else flexible_data(exams, name, priors)
  model <- if (is_core(name)) models$core else models$flexible
  fit <- sample_posterior(model, data, settings$sampling$simulation, seed, setdiff(interpreted(name), "slope_skewness"))
  fit$divergences <- if (fit$failed) NA else sum(fit$sampler[, , "divergent__"])
  fit$rhat <- if (fit$failed) NA else max(apply(fit$draws, 3, posterior::rhat), na.rm = TRUE)
  fit$bad <- fit$failed || fit$divergences > 0 || !is.finite(fit$rhat) || fit$rhat > 1.05
  fit
}

# ---- Prior predictive ------------------------------------------------------------------------

describe_exams <- function(exams) {
  truth <- attr(exams, "truth")
  first <- exams$y[!duplicated(exams$eye_id)]
  data.frame(
    level_mean = mean(first), level_sd = stats::sd(first), slope_mean = mean(truth$slope), slope_sd = stats::sd(truth$slope),
    slope_p01 = stats::quantile(truth$slope, 0.01, names = FALSE), slope_p99 = stats::quantile(truth$slope, 0.99, names = FALSE),
    faster_than_3 = mean(truth$slope < -3), faster_than_1 = mean(truth$slope < -1), better_than_2 = mean(truth$slope > 2),
    outside_scale = mean(exams$y < -35 | exams$y > 5)
  )
}

prior_data_set <- function(name, i, priors, settings) {
  set.seed(settings$seeds$prior + 100000L * match(name, c("M3", "M4", "M5")) + i)
  p <- draw_prior(priors, name)
  exams <- simulate_outcomes(simulate_design(settings$prior_predictive$patients), p)
  cbind(model = name, data_set = i, as.data.frame(p), describe_exams(exams))
}

# ---- Simulation-based calibration ------------------------------------------------------------

sbc_once <- function(name, i, models, priors, settings) {
  seed <- settings$seeds$sbc + 100000L * match(name, c("M3", "M4", "M5")) + i
  set.seed(seed)
  truth <- draw_prior(priors, name)
  exams <- simulate_outcomes(simulate_design(settings$sbc$patients[[name]]), truth)
  fit <- fit_quick(models, exams, name, priors, settings, seed)
  if (fit$failed) return(data.frame(model = name, data_set = i, parameter = names(truth), truth = unlist(truth), rank = NA, bad = TRUE, seconds = fit$seconds))
  draws <- population_draws(fit, settings$sbc$ranks)
  ess <- apply(fit$draws, 3, posterior::ess_bulk)
  data.frame(
    model = name, data_set = i, parameter = names(truth), truth = unlist(truth), rank = vapply(names(truth), function(k) sum(draws[[k]] < truth[[k]]), 1),
    ess = unname(ess[sub("^(level|rate)$", if (is_core(name)) "\\1[1]" else "\\1", parameter_names[names(truth)])]), divergences = fit$divergences, rhat = fit$rhat, bad = fit$bad,
    seconds = fit$seconds, row.names = NULL
  )
}

# ---- Recovery with fixed parameters ----------------------------------------------------------

recovery_scenario <- function(settings, name) {
  change <- settings$recovery$scenarios[[name]]
  p <- utils::modifyList(settings$recovery$base, change[setdiff(names(change), "design")])
  design <- utils::modifyList(settings$recovery$base_design, as.list(change$design))
  p <- utils::modifyList(parameter_defaults, p)
  list(p = p, design = design)
}

true_summaries <- function(p) {
  variance <- p$tau_patient2^2 + p$tau_eye2^2 + p$lambda^2 + p$eye_lambda^2
  set.seed(1)
  n <- 2e6
  s <- p$rate + p$lambda * (1 - stats::rexp(n)) + p$eye_lambda * (1 - stats::rexp(n)) + sqrt(p$tau_patient2^2 + p$tau_eye2^2) * stats::rnorm(n)
  c(p[c("rate", "level", "tau_patient1", "tau_eye1", "sigma", "lambda", "tau_eye2")], list(
    patient_slope_sd = sqrt(p$tau_patient2^2 + p$lambda^2), total_slope_sd = sqrt(variance),
    skewness = -2 * (p$lambda^3 + p$eye_lambda^3) / variance^1.5, fast_share = mean(s < -1)))
}

derived_draws <- function(d) {
  d$patient_slope_sd <- sqrt(d$tau_patient2^2 + d$lambda^2)
  d$total_slope_sd <- sqrt(d$patient_slope_sd^2 + d$tau_eye2^2)
  d$skewness <- -2 * (d$lambda / d$total_slope_sd)^3
  d$fast_share <- fast_share(d)
  d
}

# Forecast the last exam of new eyes, and score forecasts and slopes against the truth.
score_new_eyes <- function(draws, patients, new, parts) {
  f <- forecast_bayes(draws, patients, parts$landmarks, parts$history)
  truth <- attr(new, "truth")
  slope <- truth$slope[match(parts$landmarks$eye_id, truth$eye_id)]
  y <- parts$truth
  k <- nrow(draws)
  value <- matrix(f$components$mean + f$components$sd * stats::rnorm(nrow(f$components)), k)
  ends <- apply(value, 2, stats::quantile, c(0.025, 0.5, 0.975), names = FALSE)
  fast <- slope < -1
  data.frame(
    crps = mean(vapply(seq_along(y), function(j) crps_sample(value[, j], y[j]), 1)), mae = mean(abs(ends[2, ] - y)),
    forecast_coverage = mean(y >= ends[1, ] & y <= ends[3, ]), slope_rmse = sqrt(mean((f$slopes$slope_mean - slope)^2)),
    slope_coverage = mean(slope >= f$slopes$slope_low & slope <= f$slopes$slope_high),
    fast_bias = if (any(fast)) mean((f$slopes$slope_mean - slope)[fast]) else NA,
    fast_coverage = if (any(fast)) mean((slope >= f$slopes$slope_low & slope <= f$slopes$slope_high)[fast]) else NA
  )
}

recover_once <- function(name, i, models, priors, settings) {
  s <- recovery_scenario(settings, name)
  seed <- settings$seeds$recovery + 100000L * match(name, names(settings$recovery$scenarios)) + i
  set.seed(seed)
  exams <- simulate_outcomes(do.call(simulate_design, s$design), s$p)
  design <- s$design
  design$patients <- settings$recovery$new_patients
  design$minimum <- design$minimum + 1
  new <- simulate_outcomes(do.call(simulate_design, c(design, prefix = "new")), s$p)
  parts <- split_last_exam(new)
  do.call(rbind, lapply(c("M3", "M4"), function(m) {
    fit <- fit_quick(models, exams, m, priors, settings, seed)
    out <- data.frame(scenario = name, replicate = i, model = m, failed = fit$failed, bad = fit$bad, divergences = fit$divergences, rhat = fit$rhat, seconds = fit$seconds)
    if (fit$failed) return(out)
    set.seed(seed + 1L)
    draws <- population_draws(fit, 200)
    all <- derived_draws(population_draws(fit))
    for (q in c("rate", "level", "tau_patient1", "tau_eye1", "tau_eye2", "sigma", "lambda", "patient_slope_sd", "total_slope_sd", "skewness", "fast_share")) {
      out[[q]] <- mean(all[[q]])
      out[paste0(q, c("_low", "_high"))] <- as.list(stats::quantile(all[[q]], c(0.025, 0.975), names = FALSE))
    }
    cbind(out, score_new_eyes(draws, unique(exams$patient_id), new, parts))
  }))
}

#' Individual slopes from four methods, against the truth (synthetic only)
compare_slopes <- function(name, models, priors, settings, config) {
  s <- recovery_scenario(settings, name)
  seed <- settings$seeds$slopes + match(name, names(settings$recovery$scenarios))
  set.seed(seed)
  design <- s$design
  design$patients <- settings$slope_recovery$train_patients
  train <- simulate_outcomes(do.call(simulate_design, design), s$p)
  design$patients <- settings$slope_recovery$test_patients
  test <- simulate_outcomes(do.call(simulate_design, c(design, prefix = "new")), s$p)
  truth <- attr(test, "truth")
  lines <- eye_lines(test)
  lines <- lines[match(truth$eye_id, lines$eye_id), ]
  history <- cbind(test[c("patient_id", "eye_id", "t", "y", "age_years")], same_eye = TRUE)
  end <- tapply(test$t, test$eye_id, max)
  landmarks <- data.frame(truth[c("patient_id", "eye_id")], landmark_age = Inf, landmark_t = as.numeric(end[truth$eye_id]))
  landmarks$target_t <- landmarks$landmark_t + 1
  pooled <- sum(lines$rss) / sum(lines$n - 2)
  half <- stats::qnorm(0.975)
  row <- function(method, estimate, low, high, fast) data.frame(scenario = name, method = method, eye_id = truth$eye_id, exams = lines$n,
    years = landmarks$landmark_t, true_slope = truth$slope, estimate = estimate, low = low, high = high, fast_probability = fast)
  se <- sqrt(pooled * lines$c22)
  out <- list(row("Line per eye", lines$s_hat, lines$s_hat - half * se, lines$s_hat + half * se, stats::pnorm(-1, lines$s_hat, se)))
  classic <- forecast_mixed(fit_population(train, "M3", config)$parameters, landmarks, history)
  out[[2]] <- row("M3, lme4", classic$slope_mean, classic$slope_mean - half * classic$slope_sd, classic$slope_mean + half * classic$slope_sd,
    stats::pnorm(-1, classic$slope_mean, classic$slope_sd))
  attempts <- list()
  for (m in c("M3", "M4")) {
    fit <- fit_checked(models, train, m, priors, settings, seed)
    attempts[[m]] <- cbind(scenario = name, fit$attempts)
    set.seed(seed)
    f <- forecast_bayes(population_draws(fit, 500), fit$training_patients, landmarks, history)$slopes
    out[[length(out) + 1]] <- row(paste0(m, ", Stan"), f$slope_mean, f$slope_low, f$slope_high, f$fast_probability)
  }
  list(slopes = do.call(rbind, out), attempts = do.call(rbind, attempts))
}

# ---- Posterior predictive checks -------------------------------------------------------------

skewness <- function(x) mean((x - mean(x))^3) / mean((x - mean(x))^2)^1.5

#' Quantities compared between real and replicated data
#' @param pairs Row numbers of same-day exams of a patient's two eyes.
predictive_statistics <- function(exams, pairs) {
  lines <- eye_lines(exams)
  eye <- match(exams$eye_id, lines$eye_id)
  mean_y <- as.numeric(rowsum(exams$y, eye)) / lines$n
  long <- as.numeric(tapply(exams$t, eye, max)) >= 3
  s <- lines$s_hat[long]
  residual <- exams$y - lines$a_hat[eye] - lines$s_hat[eye] * exams$t
  enough <- lines$n >= 5
  r <- (residual * sqrt(lines$n / (lines$n - 2))[eye])[enough[eye]]
  noise <- function(use) sqrt(sum(lines$rss[use]) / sum(lines$n[use] - 2))
  q <- stats::quantile(s, c(0.01, 0.05, 0.95), names = FALSE)
  c(
    level_mean = mean(mean_y), level_sd = stats::sd(mean_y), slope_mean = mean(s), slope_sd = stats::sd(s), residual_sd = noise(TRUE),
    level_skewness = skewness(mean_y), slope_skewness = skewness(s), slope_p01 = q[1], slope_p05 = q[2], slope_p95 = q[3],
    residual_sd_mild = noise(mean_y > -6), residual_sd_moderate = noise(mean_y <= -6 & mean_y > -12), residual_sd_damaged = noise(mean_y <= -12),
    residual_kurtosis = mean(r^4) / mean(r^2)^2 - 3,
    same_day_correlation = if (nrow(pairs) > 2) stats::cor(residual[pairs[, 1]], residual[pairs[, 2]], method = "spearman") else NA
  )
}

core_checks <- c("level_mean", "level_sd", "slope_mean", "slope_sd", "residual_sd")

check_predictions <- function(exams, draws, rule, seed, tolerance = 0.00137) {
  exams <- exams[order(exams$patient_id, exams$eye_id, exams$t), ]
  pairs <- same_day_pairs(exams, tolerance)
  observed <- predictive_statistics(exams, pairs)
  design <- exams[c("patient_id", "eye_id", "t", "age_years")]
  if (nrow(pairs)) design$age_years[pairs[, 2]] <- design$age_years[pairs[, 1]]
  pick <- round(seq(1, nrow(draws), length.out = rule$data_sets))
  made <- do.call(rbind, over(pick, function(k) {
    set.seed(seed + k)
    predictive_statistics(simulate_outcomes(design, draws[k, ]), pairs)
  }))
  tail <- (1 - rule$central) / 2
  low <- apply(made, 2, stats::quantile, tail, names = FALSE, na.rm = TRUE)
  high <- apply(made, 2, stats::quantile, 1 - tail, names = FALSE, na.rm = TRUE)
  middle <- apply(made, 2, stats::median, na.rm = TRUE)
  allowed <- ifelse(names(observed) == "slope_mean", 0.05, rule$tolerance * abs(middle))
  data.frame(
    quantity = names(observed), kind = ifelse(names(observed) %in% core_checks, "core", "shape"), observed = observed, replicate_median = middle,
    replicate_low = low, replicate_high = high, inside = observed >= low & observed <= high, close = abs(observed - middle) <= allowed,
    passed = ifelse(names(observed) %in% core_checks, (observed >= low & observed <= high) | abs(observed - middle) <= allowed, observed >= low & observed <= high),
    row.names = NULL
  )
}

# ---- Cross-validation ------------------------------------------------------------------------

#' Fit on the training folds and forecast the held-out patients
#' @param name Model name. M3 and M4 also forecast with both eyes when full = TRUE.
bayes_fold <- function(models, exams, tasks, histories, folds, held_out, name, priors, settings, seed, full = FALSE, training_patients = NULL) {
  held <- folds$patient_id[folds$fold == held_out]
  training <- exams[exams$patient_id %in% setdiff(folds$patient_id, held), ]
  if (length(intersect(training$patient_id, held))) stop("validation patients in training", call. = FALSE)
  if (!is.null(training_patients)) {
    # The seed depends on the fold only, so every model gets the same patients.
    set.seed(seed + held_out)
    training <- training[training$patient_id %in% sample(sort(unique(training$patient_id)), training_patients), ]
  }
  fit <- fit_checked(models, training, name, priors, settings, seed + held_out)
  attempts <- cbind(fold = held_out, fit$attempts)
  if (fit$failed) return(list(attempts = attempts))
  draws <- population_draws(fit, settings$forecast$draws)
  components <- slopes <- list()
  for (task in unique(tasks$task)) {
    landmarks <- tasks[tasks$task == task & tasks$patient_id %in% held, ]
    history <- histories[histories$task == task & histories$eye_id %in% landmarks$eye_id, ]
    blocks <- split(seq_len(nrow(landmarks)), seq_len(nrow(landmarks)) %% 16)
    for (use in c("own_eye", if (full && task == "min3") "both_eyes")) {
      parts <- over(names(blocks), function(b) {
        set.seed(seed + 1000L * held_out + as.integer(b))
        marks <- landmarks[blocks[[b]], ]
        forecast_bayes(draws, fit$training_patients, marks, history[history$eye_id %in% marks$eye_id, ], use, !is_core(name), settings$forecast$proposals)
      })
      label <- data.frame(task = task, model = name, use = use, fold = held_out)
      components[[length(components) + 1]] <- cbind(label, do.call(rbind, lapply(parts, `[[`, "components")), row.names = NULL)
      slopes[[length(slopes) + 1]] <- cbind(label, do.call(rbind, lapply(parts, `[[`, "slopes")), row.names = NULL)
    }
  }
  list(attempts = attempts, components = do.call(rbind, components), slopes = do.call(rbind, slopes),
    parameters = cbind(fold = held_out, model = name, parameter_diagnostics(fit$draws)))
}

# ---- GRAPE -----------------------------------------------------------------------------------

grape_priors <- function(settings, change = list()) {
  priors <- prior_values(settings, change[intersect(names(change), c("multiply", "set"))])
  priors$level_mean <- settings$grape$level$mean
  priors$level_sd <- settings$grape$level$sd
  priors
}

#' Bayesian version of the Phase 4A model
#' @param exams patient_id, eye_id, t, y and the centred predictors.
#' @param later Use exams after the first, with observed baseline sensitivity as a covariate.
grape_data <- function(exams, predictors, settings, change = list(), later = FALSE, use_data = TRUE) {
  if (later) {
    exams <- later_visits(exams)
    predictors <- c(predictors, "y0")
  }
  exams <- exams[order(exams$patient_id, exams$eye_id, exams$t), ]
  n <- stats::ave(exams$t, exams$eye_id, FUN = function(t) length(unique(t)))
  exams <- exams[n > 1, ]
  eyes <- exams[!duplicated(exams$eye_id), ]
  lines <- eye_lines(exams)
  factor <- if (is.null(change$effect)) 1 else change$effect
  k <- length(predictors)
  core_data(lines, FALSE, grape_priors(settings, change), as.matrix(eyes[match(lines$eye_id, eyes$eye_id), predictors]),
    list(level_sd = rep(settings$grape$effect_on_level_sd, k), rate_sd = rep(factor * settings$grape$effect_on_rate_sd, k)), use_data)
}

grape_estimands <- function(draws, later = FALSE) {
  m <- as.data.frame(posterior::as_draws_matrix(draws))
  if (later) return(data.frame(later = m[["rate[2]"]]))
  data.frame(beta_star = m[["rate[2]"]] - m$gamma * m[["level[2]"]], b3 = m[["rate[2]"]], b1 = m[["level[2]"]], gamma = m$gamma)
}

summarise_draws_table <- function(d) {
  do.call(rbind, lapply(names(d), function(k) {
    q <- stats::quantile(d[[k]], c(0.025, 0.5, 0.975), names = FALSE)
    data.frame(quantity = k, mean = mean(d[[k]]), sd = stats::sd(d[[k]]), median = q[2], low = q[1], high = q[3], above_zero = mean(d[[k]] > 0))
  }))
}

grape_recover_once <- function(i, models, design, settings, config) {
  s <- read_scenarios(config)$confounded
  seed <- settings$seeds$grape + i
  set.seed(seed)
  data <- simulate_biomarker(design, s)
  predictors <- c("rnfl", "age", "iop")
  truth <- scenario_truth(s)
  classic <- all_estimands(data, predictors, config, c(star = 0, later = 0))[1, ]
  one <- function(later) {
    fit <- sample_posterior(models$core, grape_data(data, predictors, settings, later = later), settings$sampling$simulation, seed, NULL)
    list(fit = fit, table = summarise_draws_table(grape_estimands(fit$draws, later)), divergences = sum(fit$sampler[, , "divergent__"]))
  }
  a <- one(FALSE)
  b <- one(TRUE)
  t <- rbind(a$table, b$table)
  t <- t[t$quantity %in% c("beta_star", "b3", "later"), ]
  cbind(replicate = i, t, truth = unlist(truth[t$quantity]), classic = unlist(classic[t$quantity]), singular = classic$star_singular,
    divergences = a$divergences + b$divergences, row.names = NULL)
}
