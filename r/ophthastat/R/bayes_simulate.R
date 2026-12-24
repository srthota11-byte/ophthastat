# Synthetic data for the Bayesian models. Written apart from the Stan code, so that the two check
# each other: every effect is drawn explicitly, and nothing is integrated out.

#' Exam times: one or two eyes, irregular gaps, unequal numbers of exams
simulate_design <- function(patients, minimum = 3, extra = 2.2, mean_gap = 1.1, two_eyes = 0.75, prefix = "p") {
  eyes <- ifelse(stats::runif(patients) < two_eyes, 2, 1)
  owner <- rep(seq_len(patients), eyes)
  eye <- sequence(eyes)
  # Eyes of a patient share visits; the shorter record ends earlier.
  visits <- minimum + stats::rpois(length(owner), extra)
  longest <- tapply(visits, owner, max)
  gaps <- lapply(longest, function(n) cumsum(c(0, 0.2 + stats::rgamma(n - 1, shape = 2, scale = (mean_gap - 0.2) / 2))))
  row <- rep(seq_along(owner), visits)
  t <- unlist(lapply(seq_along(owner), function(j) gaps[[owner[j]]][seq_len(visits[j])]))
  data.frame(patient_id = paste0(prefix, owner[row]), eye_id = paste0(prefix, owner[row], ":", eye[row]), t = t, age_years = t)
}

parameter_defaults <- list(lambda = 0, eye_lambda = 0, delta = 0, kappa1 = 0, kappa2 = 0, nu = Inf, tau_visit = 0)

#' Draw outcomes for given exam times and parameters
#' @param p A list or one-row data frame named as in population_draws().
#' @return exams with y and an attribute "truth" (each eye's line).
simulate_outcomes <- function(design, p) {
  p <- utils::modifyList(parameter_defaults, as.list(p))
  design <- design[order(design$patient_id, design$eye_id, design$t), ]
  first <- !duplicated(design$eye_id)
  eyes <- design[first, c("patient_id", "eye_id")]
  owner <- match(eyes$patient_id, unique(eyes$patient_id))
  pair <- function(n, sd1, sd2, rho) {
    a <- stats::rnorm(n)
    cbind(sd1 * a, sd2 * (rho * a + sqrt(1 - rho^2) * stats::rnorm(n)))
  }
  n <- max(owner)
  u <- pair(n, p$tau_patient1, p$tau_patient2, p$rho_patient)
  v <- pair(nrow(eyes), p$tau_eye1, p$tau_eye2, p$rho_eye)
  w <- stats::rexp(n)
  eyes$level <- p$level + u[owner, 1] + v[, 1]
  eyes$slope <- p$rate + p$lambda * (1 - w[owner]) + u[owner, 2] + v[, 2] + p$eye_lambda * (1 - stats::rexp(nrow(eyes)))
  row <- match(design$eye_id, eyes$eye_id)
  mu <- eyes$level[row] + eyes$slope[row] * design$t
  s <- (-mu - 7) / 10
  sd <- p$sigma * exp(p$kappa1 * s + p$kappa2 * s^2)
  e <- if (is.finite(p$nu)) stats::rt(length(mu), p$nu) else stats::rnorm(length(mu))
  visit <- if (p$tau_visit > 0) {
    key <- paste(design$patient_id, round(design$age_years, 4))
    stats::rnorm(length(unique(key)), 0, p$tau_visit)[match(key, unique(key))]
  } else 0
  design$y <- mu + sd * e + visit - p$delta * first
  row.names(design) <- NULL
  attr(design, "truth") <- eyes
  design
}

#' One draw of every parameter from the priors
draw_prior <- function(priors, model = "M3") {
  half <- function(scale) abs(stats::rnorm(1, 0, scale))
  correlation <- function() 2 * stats::rbeta(1, priors$correlation_shape, priors$correlation_shape) - 1
  flags <- model_flags(model)
  out <- list(
    level = stats::rnorm(1, priors$level_mean, priors$level_sd), rate = stats::rnorm(1, priors$rate_mean, priors$rate_sd),
    tau_patient1 = half(priors$intercept_sd_scale), tau_patient2 = half(priors$slope_sd_scale), tau_eye1 = half(priors$intercept_sd_scale),
    tau_eye2 = half(priors$slope_sd_scale), rho_patient = correlation(), rho_eye = correlation(), sigma = half(priors$sigma_scale)
  )
  if (flags$skewed) out$lambda <- half(priors$skew_scale)
  if (flags$learning) out$delta <- stats::rnorm(1, 0, priors$learning_scale)
  if (flags$level_noise) {
    out$kappa1 <- stats::rnorm(1, 0, priors$level_noise_scale)
    out$kappa2 <- stats::rnorm(1, 0, 0.4 * priors$level_noise_scale)
  }
  if (flags$heavy_tails) out$nu <- 2 + stats::rgamma(1, 2, 0.1)
  if (flags$visit_effect) out$tau_visit <- half(priors$visit_scale)
  out
}
