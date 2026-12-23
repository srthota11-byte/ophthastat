#' The full M3 fitted by nlme, a separate implementation of the same REML model
#' @return The same named vector as parameter_vector(), with the slope's standard error.
fit_nlme <- function(data) {
  data$patient_id <- factor(data$patient_id)
  data$eye_id <- factor(data$eye_id)
  # These limits only allow more iterations; the model and criterion are unchanged.
  fit <- nlme::lme(y ~ t, data, random = list(patient_id = ~t, eye_id = ~t), method = "REML",
    control = nlme::lmeControl(maxIter = 200, msMaxIter = 500, msMaxEval = 2000)
  )
  parts <- lapply(fit$modelStruct$reStruct, function(s) as.matrix(s) * fit$sigma^2)
  p <- list(degree = 1, beta = unname(nlme::fixef(fit)), sigma = fit$sigma, patient = unname(parts$patient_id), eye = unname(parts$eye_id))
  c(parameter_vector(p), slope_se = sqrt(stats::vcov(fit)[2, 2]), reml_log_likelihood = as.numeric(stats::logLik(fit)))
}
