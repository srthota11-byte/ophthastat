# Synthetic data with known parameters. Nothing here describes a real patient.

covariance <- function(sd_intercept, sd_slope, correlation) {
  off <- correlation * sd_intercept * sd_slope
  matrix(c(sd_intercept^2, off, off, sd_slope^2), 2)
}

base_scenario <- list(
  intercept = -6, slope = -0.25, patient = covariance(3, 0.25, 0.2), eye = covariance(2.5, 0.2, 0.2),
  sigma = 1.3, patients = 200, minimum_visits = 3, extra_visits = 2.2, mean_gap = 1.1,
  slope_shape = "normal", noise = "constant"
)

#' The scenarios of docs/PHASE_2_SPECIFICATION.md, section 5
simulation_scenarios <- function() {
  change <- function(...) utils::modifyList(base_scenario, list(...))
  list(
    base = base_scenario,
    high_noise = change(sigma = 2.5),
    strong_progression = change(slope = -1),
    zero_progression = change(slope = 0),
    small_variances = change(patient = covariance(3, 0.05, 0), eye = covariance(2.5, 0.03, 0)),
    few_patients_and_visits = change(patients = 50, extra_visits = 0.5),
    noise_grows_with_damage = change(noise = "level"),
    skewed_slopes = change(slope_shape = "exponential")
  )
}

correlated <- function(n, sigma) matrix(stats::rnorm(2 * n), n) %*% chol(sigma + diag(1e-12, 2))

#' Simulate exams with irregular spacing and unequal numbers of visits
#' @return Exams (patient_id, eye_id, t, y) with an attribute "truth" holding each eye's true line.
simulate_exams <- function(s, patients = s$patients, prefix = "p") {
  patient <- correlated(patients, s$patient)
  if (s$slope_shape == "exponential") {
    # Same mean and SD as the normal case, with a long tail of fast decline.
    sd <- sqrt(s$patient[2, 2])
    patient[, 2] <- sd - stats::rexp(patients, 1 / sd)
  }
  eyes <- ifelse(stats::runif(patients) < 0.75, 2, 1)
  owner <- rep(seq_len(patients), eyes)
  effect <- patient[owner, , drop = FALSE] + correlated(length(owner), s$eye)
  truth <- data.frame(
    patient_id = paste0(prefix, owner), eye_id = paste0(prefix, owner, ":", sequence(eyes)),
    intercept = s$intercept + effect[, 1], slope = s$slope + effect[, 2]
  )
  visits <- s$minimum_visits + stats::rpois(length(owner), s$extra_visits)
  row <- rep(seq_along(owner), visits)
  gap <- 0.2 + stats::rgamma(length(row), shape = 2, scale = (s$mean_gap - 0.2) / 2)
  gap[!duplicated(row)] <- 0
  t <- stats::ave(gap, row, FUN = cumsum)
  level <- truth$intercept[row] + truth$slope[row] * t
  noise <- if (s$noise == "level") s$sigma * pmax(0.4, 0.4 + 0.1 * -level) else s$sigma
  exams <- data.frame(
    patient_id = truth$patient_id[row], eye_id = truth$eye_id[row], t = t,
    y = level + stats::rnorm(length(t), 0, noise)
  )
  attr(exams, "truth") <- truth
  exams
}

# Hide the last exam of each eye and forecast it from the earlier ones.
split_last_exam <- function(exams) {
  last <- !duplicated(exams$eye_id, fromLast = TRUE)
  history <- cbind(exams[!last, ], same_eye = TRUE, age_years = 0)
  target <- exams[last, ]
  final <- history[!duplicated(history$eye_id, fromLast = TRUE), ]
  landmarks <- data.frame(
    patient_id = target$patient_id, eye_id = target$eye_id, target_t = target$t, landmark_age = 0,
    landmark_t = final$t[match(target$eye_id, final$eye_id)]
  )
  list(history = history, landmarks = landmarks, truth = target$y)
}

true_parameters <- function(s) {
  list(
    model = "M3", degree = 1, beta = c(s$intercept, s$slope), beta_covariance = matrix(0, 2, 2),
    patient = s$patient, eye = s$eye, sigma = s$sigma, training_patients = "none"
  )
}

#' One replicate: recover the parameters, then forecast patients nobody has seen
simulate_once <- function(name, replicate, config, scenarios = simulation_scenarios()) {
  s <- scenarios[[name]]
  set.seed(config$simulation$seed + 100000L * match(name, names(scenarios)) + replicate)
  exams <- simulate_exams(s)
  fitted <- fit_population(exams, "M3", config)
  p <- fitted$parameters
  out <- data.frame(
    scenario = name, replicate = replicate, attempts = nrow(fitted$attempts),
    warnings = sum(!fitted$attempts$converged), any_singular = any(fitted$attempts$singular, na.rm = TRUE),
    failed = is.null(p)
  )
  if (is.null(p)) return(out)
  out <- cbind(out, level = p$level, final_singular = p$singular, t(parameter_vector(p)),
    intercept_se = sqrt(p$beta_covariance[1, 1]), slope_se = sqrt(p$beta_covariance[2, 2])
  )
  new <- simulate_exams(s, config$simulation$new_patients, prefix = "new")
  parts <- split_last_exam(new)
  truth <- attr(new, "truth")
  true_slope <- truth$slope[match(parts$landmarks$eye_id, truth$eye_id)]
  mixed <- forecast_mixed(p, parts$landmarks, parts$history)
  oracle <- forecast_mixed(true_parameters(s), parts$landmarks, parts$history)
  simple <- forecast_simple(parts$landmarks, parts$history, cbind(exams, same_eye = TRUE), p$training_patients)
  z <- stats::qnorm(0.975)
  covered <- function(centre, sd, value) mean(abs(value - centre) <= z * sd)
  cbind(out,
    mae_m3 = mean(abs(mixed$mean - parts$truth)), mae_oracle = mean(abs(oracle$mean - parts$truth)),
    mae_m0 = mean(abs(simple$mean[simple$model == "M0"] - parts$truth)),
    mae_m1 = mean(abs(simple$mean[simple$model == "M1"] - parts$truth)),
    forecast_bias = mean(mixed$mean - parts$truth),
    prediction_coverage = covered(mixed$mean, mixed$sd, parts$truth),
    prediction_coverage_with_beta = covered(mixed$mean, mixed$sd_with_beta, parts$truth),
    conditional_slope_coverage = covered(mixed$slope_mean, mixed$slope_sd, true_slope),
    conditioning_error = sqrt(mean((mixed$mean - oracle$mean)^2))
  )
}

#' Pooled and unpooled slopes against true slopes (synthetic only)
simulate_slope_recovery <- function(name, config, patients = 5000, scenarios = simulation_scenarios()) {
  s <- scenarios[[name]]
  set.seed(config$simulation$seed + 9000L + match(name, names(scenarios)))
  exams <- simulate_exams(s, patients)
  truth <- attr(exams, "truth")
  lines <- own_eye_summary(cbind(exams, same_eye = TRUE))
  lines <- lines[match(truth$eye_id, lines$eye_id), ]
  p <- fit_population(simulate_exams(s, 1000, prefix = "train"), "M3", config)$parameters
  history <- cbind(exams, same_eye = TRUE, age_years = 0)
  end <- stats::aggregate(t ~ eye_id, exams, max)
  landmarks <- data.frame(truth[c("patient_id", "eye_id")], landmark_age = 0)
  landmarks$landmark_t <- end$t[match(landmarks$eye_id, end$eye_id)]
  landmarks$target_t <- landmarks$landmark_t + 1
  pooled <- forecast_mixed(p, landmarks, history)
  data.frame(
    scenario = name, eye_id = truth$eye_id, exams = lines$n, years = landmarks$landmark_t,
    true_slope = truth$slope, observed_slope = lines$slope, model_slope = pooled$slope_mean,
    model_slope_sd = pooled$slope_sd
  )
}
