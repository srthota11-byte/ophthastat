# H3's regression: recovery, agreement with a second implementation, and refusals.
risk_config <- function() yaml::read_yaml(normalizePath(file.path(testthat::test_path(), "..", "..", "..", "..", "config", "risk_models.yaml")))
three <- c("age", "mtd", "psd")

made_up <- function(patients = 200, seed = 1) {
  set.seed(seed)
  id <- rep(sprintf("p%03d", seq_len(patients)), each = 2)
  d <- data.frame(patient_id = id, eye_id = paste0(id, c(":R", ":L")), set = "train", fold = rep(rep_len(1:5, patients), each = 2),
    age = rep(stats::rnorm(patients), each = 2), mtd = stats::rnorm(2 * patients), psd = stats::rnorm(2 * patients))
  d$y <- -0.2 - 0.3 * d$age + 0.2 * d$mtd + rep(stats::rnorm(patients, 0, 0.5), each = 2) + stats::rnorm(2 * patients, 0, 0.5)
  d[-seq(2, 80, 2), ] # forty patients have one eye
}

test_that("lme4 agrees with nlme, and recovers the coefficients", {
  d <- made_up(2000)
  p <- fit_risk(d, three, risk_config())$parameters
  other <- nlme::lme(y ~ age + mtd + psd, random = ~ 1 | patient_id, data = d)
  expect_equal(unname(p$beta), unname(nlme::fixef(other)), tolerance = 1e-4)
  expect_equal(sqrt(p$patient_variance), as.numeric(nlme::VarCorr(other)[1, 2]), tolerance = 1e-3)
  expect_equal(unname(p$beta), c(-0.2, -0.3, 0.2, 0), tolerance = 0.1)
})

test_that("a new patient gets the fixed effects and the whole variance", {
  d <- made_up()
  p <- fit_risk(d, three, risk_config())$parameters
  new <- data.frame(patient_id = "x", eye_id = "x:R", age = 1, mtd = 2, psd = -1)
  out <- predict_risk(p, new)
  expect_equal(out$mean, sum(p$beta * c(1, 1, 2, -1)))
  expect_equal(out$sd^2, drop(c(1, 1, 2, -1) %*% p$covariance %*% c(1, 1, 2, -1)) + p$patient_variance + p$residual_variance)
})

test_that("held-out outcomes change none of their predictions", {
  d <- made_up()
  models <- list(H3 = three)
  before <- cross_validate_risk(d, models, risk_config())$predictions
  d$y[d$fold == 1] <- 99
  after <- cross_validate_risk(d, models, risk_config())$predictions
  expect_identical(after[after$fold == 1, ], before[before$fold == 1, ])
  expect_false(isTRUE(all.equal(after$mean[after$fold == 2], before$mean[before$fold == 2])))
  expect_setequal(before$eye_id, d$eye_id)
  expect_false(anyDuplicated(before$eye_id) > 0)
})

test_that("leaks and broken inputs are refused", {
  d <- made_up()
  p <- fit_risk(d, three, risk_config())$parameters
  expect_error(predict_risk(p, transform(d[1:2, ], y = NA_real_)), "both training and prediction")
  new <- transform(d[1:2, ], patient_id = "new")
  expect_error(predict_risk(p, new), "must be blank")
  expect_error(predict_risk(p, transform(new, y = NA_real_, mtd = NA_real_)), "missing predictor")
  expect_error(fit_risk(transform(d, y = NA_real_), three, risk_config()), "missing outcome")
  expect_error(cross_validate_risk(transform(d, fold = seq_len(nrow(d)) %% 5 + 1), list(H3 = three), risk_config()), "more than one fold")
})

test_that("one eye per patient falls back to least squares, and weights are used", {
  d <- made_up()
  one <- fit_risk(d[!duplicated(d$patient_id), ], three, risk_config())
  expect_equal(one$attempts$optimiser, "least squares")
  expect_equal(one$parameters$patient_variance, 0)
  d$precision <- rep_len(c(0.5, 1, 1.5), nrow(d))
  weighted <- fit_risk(d, three, risk_config())$parameters
  other <- nlme::lme(y ~ age + mtd + psd, random = ~ 1 | patient_id, data = d, weights = nlme::varFixed(~ I(1 / precision)))
  expect_equal(unname(weighted$beta), unname(nlme::fixef(other)), tolerance = 1e-4)
})

test_that("a fit that never converges is reported, not replaced", {
  config <- risk_config()
  config$fitting$optimisers <- c("no_such_optimiser", "nor_this")
  out <- fit_risk(made_up(), three, config)
  expect_null(out$parameters)
  expect_equal(nrow(out$attempts), 2)
  expect_false(any(out$attempts$converged))
})
