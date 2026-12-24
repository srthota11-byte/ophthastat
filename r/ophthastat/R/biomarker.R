# E1 and E2: baseline measurements and later change of mean sensitivity in GRAPE.
# docs/PHASE_4A_SPECIFICATION.md defines the estimands. Data have one row per exam with
# patient_id, eye_id, visit, t, y and the centred, scaled baseline predictors.

e1_formula <- function(predictors, step, baseline = FALSE) {
  terms <- c(predictors, if (baseline) "y0")
  stats::as.formula(paste("y ~ (", paste(c("1", terms), collapse = " + "), ") * t +",
    grouping_term(step$patient, "patient_id"), "+", grouping_term(step$eye, "eye_id")), env = globalenv())
}

#' Fit once, quickly. Used inside simulations and the bootstrap.
quick_fit <- function(formula, data) {
  fit <- tryCatch(suppressMessages(suppressWarnings(lme4::lmer(formula, data, REML = TRUE,
    control = lme4::lmerControl(optimizer = "nloptwrap", calc.derivs = FALSE, check.conv.singular = "ignore")
  ))), error = function(e) NULL)
  if (is.null(fit) || !isTRUE(fit@optinfo$conv$opt == 0)) return(NULL)
  fit
}

#' Slope differences for every predictor: b3, beta-star and their parts
#'
#' beta-star = b3 - gamma * b1, with gamma = cov(intercept, slope) / var(intercept),
#' patient and eye parts added.
estimands <- function(fit, predictors) {
  p <- extract_parameters(fit, "E1", 1)
  total <- p$patient + p$eye
  gamma <- if (total[1, 1] > 0) total[1, 2] / total[1, 1] else NA_real_
  b <- lme4::fixef(fit)
  v <- as.matrix(stats::vcov(fit))
  do.call(rbind, lapply(predictors, function(k) {
    slope <- grep(paste0("^(", k, ":t|t:", k, ")$"), names(b), value = TRUE)
    data.frame(predictor = k, b1 = b[[k]], b3 = b[[slope]], b3_se = sqrt(v[slope, slope]),
      gamma = gamma, beta_star = b[[slope]] - gamma * b[[k]], mean_slope = b[["t"]])
  }))
}

#' Fit along the plan's simplification order, keeping every attempt
#' @param stop_at_first Use the first step that converges, even if singular.
fit_steps <- function(data, predictors, config, baseline = FALSE, stop_at_first = FALSE) {
  attempts <- list()
  usable <- NULL
  for (step in config$ladder) {
    for (optimiser in config$fitting$optimisers) {
      result <- attempt_fit(e1_formula(predictors, step, baseline), data, optimiser, config)
      attempts[[length(attempts) + 1]] <- cbind(level = step$level, step = step$name, result$record)
      if (result$record$converged) break
    }
    if (result$record$converged) {
      usable <- list(fit = result$fit, step = step, singular = result$record$singular)
      if (stop_at_first || !usable$singular) break
    }
  }
  c(usable, list(attempts = do.call(rbind, attempts)))
}

# The same rule with quick fits.
quick_steps <- function(data, predictors, config, baseline = FALSE) {
  usable <- NULL
  for (step in config$ladder) {
    fit <- quick_fit(e1_formula(predictors, step, baseline), data)
    if (is.null(fit)) next
    usable <- list(fit = fit, step = step, singular = lme4::isSingular(fit, tol = config$fitting$singular_tolerance))
    if (!usable$singular) break
  }
  usable
}

#' Later exams only, with the observed baseline as a covariate
#' @param exams_in_baseline 1 uses the first exam; 2 uses the mean of the first two.
later_visits <- function(data, exams_in_baseline = 1) {
  data <- data[order(data$patient_id, data$eye_id, data$t), ]
  position <- stats::ave(data$t, data$eye_id, FUN = seq_along)
  start <- data[position <= exams_in_baseline, ]
  y0 <- tapply(start$y, as.character(start$eye_id), mean)
  later <- data[position > exams_in_baseline, ]
  later$y0 <- as.numeric(y0[as.character(later$eye_id)])
  later$y0 <- later$y0 - mean(y0)
  later
}

#' Resample patients. Both eyes and all visits travel together, and every copy is a new patient.
resample_patients <- function(data) {
  rows <- split(seq_len(nrow(data)), as.character(data$patient_id))
  drawn <- sample.int(length(rows), replace = TRUE)
  index <- unlist(rows[drawn], use.names = FALSE)
  copy <- rep(seq_along(drawn), lengths(rows[drawn]))
  out <- data[index, ]
  out$patient_id <- paste0(copy, "/", out$patient_id)
  out$eye_id <- paste0(copy, "/", out$eye_id)
  out
}

find_step <- function(config, level) Filter(function(s) s$level == level, config$ladder)[[1]]

#' All estimands from one data set, with given structures
#' @param levels Named vector: level used for "star" (b3 and beta-star) and "later".
all_estimands <- function(data, predictors, config, levels, unadjusted = FALSE, exams_in_baseline = 1) {
  singular <- function(f) lme4::isSingular(f, tol = config$fitting$singular_tolerance)
  one <- quick_fit(e1_formula(predictors, find_step(config, levels[["star"]])), data)
  two <- quick_fit(e1_formula(predictors, find_step(config, levels[["later"]]), TRUE), later_visits(data, exams_in_baseline))
  empty <- data.frame(predictor = predictors, b1 = NA_real_, b3 = NA_real_, b3_se = NA_real_, gamma = NA_real_, beta_star = NA_real_, mean_slope = NA_real_)
  out <- if (is.null(one)) empty else estimands(one, predictors)
  late <- if (is.null(two)) empty else estimands(two, predictors)
  out$later <- late$b3
  out$later_se <- late$b3_se
  out$star_failed <- is.null(one)
  out$star_singular <- if (is.null(one)) NA else singular(one)
  out$later_failed <- is.null(two)
  out$later_singular <- if (is.null(two)) NA else singular(two)
  if (unadjusted) {
    three <- quick_fit(e1_formula(predictors[1], find_step(config, 0)), data)
    out$unadjusted <- c(if (is.null(three)) NA_real_ else estimands(three, predictors[1])$b3, rep(NA_real_, length(predictors) - 1))
  }
  out
}

#' Patient-level bootstrap of every estimand
bootstrap_estimands <- function(data, predictors, config, levels, resamples, seed, ..., cores = parallel::detectCores()) {
  chunks <- split(seq_len(resamples), ceiling(seq_len(resamples) / 50))
  bind_rows(over(chunks, function(ids) do.call(rbind, lapply(ids, function(b) {
    set.seed(seed + b)
    cbind(resample = b, all_estimands(resample_patients(data), predictors, config, levels, ...))
  })), cores = cores))
}

# ---- Synthetic data ---------------------------------------------------------------------------

#' True quantities implied by a scenario
scenario_truth <- function(s) {
  gamma <- s$correlation * s$slope_sd / s$intercept_sd
  lambda <- s$intercept_sd^2 / (s$intercept_sd^2 + s$residual_sd^2)
  b3 <- s$beta_star + gamma * s$b1
  list(gamma = gamma, b1 = s$b1, b3 = b3, beta_star = s$beta_star, later = b3 - lambda * gamma * s$b1)
}

read_scenarios <- function(config) lapply(config$validation$scenarios, function(change) utils::modifyList(config$validation$base, as.list(change)))

#' Synthetic GRAPE-like data on given visit times
#' @param design patient_id, eye_id, visit and t of real or made-up exams. No outcome is used.
simulate_biomarker <- function(design, s) {
  copies <- ceiling(s$patients / length(unique(design$patient_id)))
  if (copies > 1) {
    design <- do.call(rbind, lapply(seq_len(copies), function(k) {
      transform(design, patient_id = paste0(k, "/", patient_id), eye_id = paste0(k, "/", eye_id))
    }))
  }
  eyes <- design[!duplicated(design$eye_id), c("patient_id", "eye_id")]
  owner <- match(eyes$patient_id, unique(eyes$patient_id))
  n <- max(owner)
  m <- nrow(eyes)
  shared <- function(share) sqrt(share) * stats::rnorm(n)[owner] + sqrt(1 - share) * stats::rnorm(m)
  eyes$rnfl <- s$rnfl_sd * shared(s$rnfl_patient_share)
  eyes$age <- 1.5 * stats::rnorm(n)[owner]
  eyes$iop <- shared(0.5)
  eyes$cct <- shared(0.9)
  z <- shared(s$patient_share)
  w <- shared(s$patient_share)
  if (s$slope_shape == "exponential") {
    # Same mean and variance as the normal case, with a long tail of fast loss.
    w <- sqrt(s$patient_share) * (1 - stats::rexp(n))[owner] + sqrt(1 - s$patient_share) * (1 - stats::rexp(m))
  }
  truth <- scenario_truth(s)
  start <- 21 + truth$b1 * eyes$rnfl - 0.5 * eyes$age + s$intercept_sd * z
  slope <- s$mean_slope + truth$b3 * eyes$rnfl - 0.05 * eyes$age - 0.03 * eyes$iop +
    s$slope_sd * (s$correlation * z + sqrt(1 - s$correlation^2) * w)
  if (s$floor) {
    # The clinic would record no less than 57 um (mean 80 um) plus a little noise.
    lowest <- (57 - 80) / 10
    eyes$rnfl <- ifelse(eyes$rnfl < lowest, lowest + 0.2 * stats::rnorm(m), eyes$rnfl)
  }
  if (s$missing > 0) {
    lean <- -as.numeric(scale(start))
    chance <- stats::plogis(stats::qlogis(s$missing) - 0.3 + lean)
    eyes$rnfl[stats::runif(m) < chance] <- NA
  }
  row <- match(design$eye_id, eyes$eye_id)
  level <- start[row] + slope[row] * design$t
  noise <- if (s$noise == "level") s$residual_sd * pmax(0.5, 1 + 0.08 * (21 - level)) else s$residual_sd
  # Heavy tails: t with 5 degrees of freedom, scaled to the same SD.
  error <- if (s$noise == "heavy_tails") stats::rt(nrow(design), 5) * sqrt(3 / 5) else stats::rnorm(nrow(design))
  cbind(design[c("patient_id", "eye_id", "visit", "t")], y = level + noise * error,
    eyes[row, c("rnfl", "age", "iop", "cct")], row.names = NULL)
}

validation_seed <- function(config, name, replicate) {
  config$validation$seed + 100000L * match(name, names(config$validation$scenarios)) + replicate
}

#' One synthetic data set: beta-star from the full structure and after the plan's simplification
validate_once <- function(name, replicate, design, config) {
  s <- read_scenarios(config)[[name]]
  set.seed(validation_seed(config, name, replicate))
  data <- simulate_biomarker(design, s)
  data <- data[!is.na(data$rnfl), ]
  predictors <- c("rnfl", "age", "iop")
  out <- all_estimands(data, predictors, config, c(star = 0, later = 0))[1, ]
  plan <- quick_steps(data, predictors, config)
  late <- quick_steps(later_visits(data), predictors, config, TRUE)
  mine <- function(f) if (is.null(f)) data.frame(b3 = NA, b3_se = NA, beta_star = NA) else estimands(f$fit, predictors)[1, ]
  plan_values <- mine(plan)
  late_values <- mine(late)
  cbind(scenario = name, replicate = replicate, out,
    plan_b3 = plan_values$b3, plan_b3_se = plan_values$b3_se, plan_beta_star = plan_values$beta_star,
    plan_level = if (is.null(plan)) NA else plan$step$level, plan_singular = if (is.null(plan)) NA else plan$singular,
    plan_later = late_values$b3, plan_later_se = late_values$b3_se,
    plan_later_level = if (is.null(late)) NA else late$step$level, row.names = NULL)
}

#' Does the patient-level bootstrap interval cover the truth?
cover_once <- function(name, replicate, design, config, resamples) {
  set.seed(validation_seed(config, name, 50000L + replicate))
  data <- simulate_biomarker(design, read_scenarios(config)[[name]])
  predictors <- c("rnfl", "age", "iop")
  levels <- c(star = 0, later = 0)
  estimate <- all_estimands(data, predictors, config, levels)[1, ]
  boot <- bootstrap_estimands(data, predictors, config, levels, resamples, validation_seed(config, name, 60000L) + 1000L * replicate, cores = 1L)
  boot <- boot[boot$predictor == "rnfl", ]
  do.call(rbind, lapply(c("beta_star", "b3", "later"), function(k) {
    ends <- stats::quantile(boot[[k]], c(0.025, 0.975), na.rm = TRUE, names = FALSE)
    data.frame(scenario = name, replicate = replicate, estimand = k, estimate = estimate[[k]], low = ends[1], high = ends[2],
      failed = mean(is.na(boot[[k]])), singular = mean(if (k == "later") boot$later_singular else boot$star_singular, na.rm = TRUE))
  }))
}

# ---- Multiple imputation of RNFL --------------------------------------------------------------

imputation_parameters <- function(data, config) {
  predictors <- c("rnfl", "age", "iop")
  fit <- quick_fit(e1_formula(predictors, find_step(config, 0)), data)
  eyes <- data[!duplicated(data$eye_id), ]
  thickness <- tryCatch(suppressMessages(suppressWarnings(lme4::lmer(rnfl ~ age + iop + cct + (1 | patient_id), eyes))), error = function(e) NULL)
  if (is.null(fit) || is.null(thickness)) return(NULL)
  p <- extract_parameters(fit, "E1", 1)
  list(b = lme4::fixef(fit), patient = p$patient, eye = p$eye, sigma = p$sigma, a = lme4::fixef(thickness),
    between = as.numeric(lme4::VarCorr(thickness)$patient_id), within = stats::sigma(thickness)^2)
}

#' Mean and covariance of one patient's missing RNFL values, given everything else
missing_rnfl <- function(d, p) {
  eyes <- d[!duplicated(d$eye_id), ]
  gone <- is.na(eyes$rnfl)
  centre <- as.numeric(p$a["(Intercept)"] + p$a["age"] * eyes$age + p$a["iop"] * eyes$iop + p$a["cct"] * eyes$cct)
  spread <- p$between + diag(p$within, nrow(eyes))
  m <- centre[gone]
  v <- spread[gone, gone, drop = FALSE]
  if (any(!gone)) {
    k <- spread[gone, !gone, drop = FALSE] %*% solve(spread[!gone, !gone, drop = FALSE])
    m <- m + as.numeric(k %*% (eyes$rnfl[!gone] - centre[!gone]))
    v <- v - k %*% spread[!gone, gone, drop = FALSE]
  }
  b <- p$b
  term <- function(k) b[[grep(paste0("^(", k, ":t|t:", k, ")$"), names(b))]]
  known <- ifelse(is.na(d$rnfl), 0, d$rnfl)
  mean_y <- b[["(Intercept)"]] + b[["rnfl"]] * known + b[["age"]] * d$age + b[["iop"]] * d$iop +
    d$t * (b[["t"]] + term("rnfl") * known + term("age") * d$age + term("iop") * d$iop)
  z <- cbind(1, d$t)
  same <- outer(d$eye_id, d$eye_id, "==")
  noise <- z %*% p$patient %*% t(z) + same * (z %*% p$eye %*% t(z)) + diag(p$sigma^2, nrow(d))
  h <- outer(d$eye_id, eyes$eye_id[gone], "==") * (b[["rnfl"]] + term("rnfl") * d$t)
  weight <- t(h) %*% solve(noise)
  precision <- solve(v) + weight %*% h
  covariance <- solve(precision)
  list(eyes = eyes$eye_id[gone], covariance = covariance,
    mean = as.numeric(covariance %*% (solve(v, m) + weight %*% (d$y - mean_y))))
}

draw_rnfl <- function(data, p) {
  original <- data
  for (d in split(data, as.character(data$patient_id))) {
    if (!anyNA(d$rnfl)) next
    q <- missing_rnfl(d, p)
    value <- q$mean + as.numeric(t(chol((q$covariance + t(q$covariance)) / 2)) %*% stats::rnorm(length(q$mean)))
    for (i in seq_along(q$eyes)) original$rnfl[data$eye_id == q$eyes[i]] <- value[i]
  }
  original
}

#' One imputed data set: parameters from a patient resample, then draws for the original data
impute_once <- function(data, config, iterations) {
  sample <- resample_patients(data)
  gone <- is.na(sample$rnfl)
  p <- imputation_parameters(sample[!gone, ], config)
  if (is.null(p)) stop("the imputation model could not be fitted", call. = FALSE)
  trace <- list()
  for (i in seq_len(iterations)) {
    filled <- draw_rnfl(sample, p)
    new <- imputation_parameters(filled, config)
    if (!is.null(new)) p <- new
    trace[[i]] <- data.frame(iteration = i, b3 = p$b[[grep("^(rnfl:t|t:rnfl)$", names(p$b))]],
      mean_imputed = if (any(gone)) mean(filled$rnfl[gone]) else NA_real_, kept_old = is.null(new))
  }
  list(data = draw_rnfl(data, p), trace = do.call(rbind, trace))
}

#' Rubin's rules
pool <- function(estimate, variance) {
  m <- length(estimate)
  within <- mean(variance)
  between <- stats::var(estimate)
  total <- within + (1 + 1 / m) * between
  df <- (m - 1) * (1 + within / ((1 + 1 / m) * between))^2
  half <- stats::qt(0.975, df) * sqrt(total)
  data.frame(estimate = mean(estimate), se = sqrt(total), low = mean(estimate) - half, high = mean(estimate) + half,
    within_sd = sqrt(within), between_sd = sqrt(between), share_from_missing = (1 + 1 / m) * between / total)
}

#' Complete cases and imputation on the same synthetic data
validate_imputation <- function(name, replicate, design, config) {
  rule <- config$validation$imputation
  set.seed(validation_seed(config, name, 80000L + replicate))
  data <- simulate_biomarker(design, read_scenarios(config)[[name]])
  predictors <- c("rnfl", "age", "iop")
  levels <- c(star = 0, later = 0)
  complete <- all_estimands(data[!is.na(data$rnfl), ], predictors, config, levels)[1, ]
  sets <- do.call(rbind, lapply(seq_len(rule$datasets), function(m) {
    all_estimands(impute_once(data, config, rule$iterations)$data, predictors, config, levels)[1, ]
  }))
  do.call(rbind, lapply(c("beta_star", "b3", "later"), function(k) data.frame(scenario = name, replicate = replicate,
    estimand = k, complete_cases = complete[[k]], imputed = mean(sets[[k]], na.rm = TRUE), eyes_missing = length(unique(data$eye_id[is.na(data$rnfl)])))))
}

# ---- Real data --------------------------------------------------------------------------------

#' Fit both models of one cohort with the structure rule in the settings
#'
#' "plan": the simplification order of the plan. "full": the full structure even if singular; the
#' order is used only if it does not converge.
choose_structures <- function(data, predictors, config, exams_in_baseline = 1) {
  first <- identical(config$structure_rule, "full")
  star <- fit_steps(data, predictors, config, FALSE, first)
  later <- fit_steps(later_visits(data, exams_in_baseline), predictors, config, TRUE, first)
  if (is.null(star$fit) || is.null(later$fit)) stop("no model converged", call. = FALSE)
  list(star = star, later = later, levels = c(star = star$step$level, later = later$step$level),
    attempts = rbind(cbind(model = "all exams", star$attempts), cbind(model = "later exams", later$attempts)))
}

#' Point estimates from the carefully fitted models
point_estimates <- function(models, predictors) {
  out <- estimands(models$star$fit, predictors)
  late <- estimands(models$later$fit, predictors)
  out$later <- late$b3
  out$later_se <- late$b3_se
  out$star_step <- models$star$step$name
  out$later_step <- models$later$step$name
  out$star_singular <- models$star$singular
  out$later_singular <- models$later$singular
  out
}

#' Every fixed effect and variance of one fitted model
describe_fit <- function(fit) {
  p <- extract_parameters(fit, "E1", 1)
  correlation <- function(v) if (v[1, 1] * v[2, 2] > 0) v[1, 2] / sqrt(v[1, 1] * v[2, 2]) else NA_real_
  spread <- c(patient_intercept_sd = sqrt(p$patient[1, 1]), patient_slope_sd = sqrt(p$patient[2, 2]),
    patient_correlation = correlation(p$patient), eye_intercept_sd = sqrt(p$eye[1, 1]), eye_slope_sd = sqrt(p$eye[2, 2]),
    eye_correlation = correlation(p$eye), residual_sd = p$sigma)
  b <- lme4::fixef(fit)
  rbind(data.frame(kind = "fixed effect", term = names(b), estimate = unname(b), se = sqrt(diag(as.matrix(stats::vcov(fit))))),
    data.frame(kind = "variance", term = names(spread), estimate = unname(spread), se = NA_real_))
}

#' Each patient left out in turn
leave_one_out <- function(data, predictors, config, levels) {
  ids <- unique(as.character(data$patient_id))
  bind_rows(over(ids, function(id) {
    cbind(patient_id = id, all_estimands(data[as.character(data$patient_id) != id, ], predictors, config, levels)[1, ])
  }))
}
