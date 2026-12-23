# Made-up settings and data for the model tests.
model_config <- function() {
  yaml::read_yaml(normalizePath(file.path(testthat::test_path(), "..", "..", "..", "..", "config", "models.yaml")))
}

make_parameters <- function(...) {
  p <- list(
    model = "M3", degree = 1, beta = c(-6, -0.3), beta_covariance = diag(c(0.04, 0.001)),
    patient = matrix(c(9, 0.15, 0.15, 0.06), 2), eye = matrix(c(6, 0.1, 0.1, 0.04), 2), sigma = 1.3,
    training_patients = "someone else"
  )
  utils::modifyList(p, list(...))
}
