exams <- function(t, y, same_eye = TRUE) data.frame(t = t, y = y, same_eye = same_eye)

test_that("the conditional mean and variance match a hand calculation", {
  # Random intercept only: the textbook shrinkage formula.
  p <- make_parameters(patient = diag(c(3, 0)), eye = diag(c(1, 0)), beta = c(-5, 0), sigma = 2)
  h <- exams(c(0, 1, 2), c(-8, -7, -9))
  weight <- 4 / (4 + 4 / 3)
  out <- condition_and_forecast(p, h, 3)
  expect_equal(out[["mean"]], -5 + weight * (-8 + 5))
  expect_equal(out[["sd"]], sqrt(4 * (1 - weight) + 4))
})

test_that("both ways of writing the conditional distribution agree", {
  p <- make_parameters()
  h <- exams(c(0, 0.8, 2.1, 0, 0.9), c(-7, -8.2, -7.7, -4, -5), c(TRUE, TRUE, TRUE, FALSE, FALSE))
  # Effects form: patient (2), this eye (2), other eye (2).
  one <- cbind(1, h$t)
  z <- cbind(one, one * h$same_eye, one * !h$same_eye)
  g <- matrix(0, 6, 6)
  g[1:2, 1:2] <- p$patient
  g[3:4, 3:4] <- g[5:6, 5:6] <- p$eye
  posterior <- solve(solve(g) + crossprod(z) / p$sigma^2)
  effects <- posterior %*% crossprod(z, h$y - one %*% p$beta) / p$sigma^2
  row <- c(1, 3.5, 1, 3.5, 0, 0)
  out <- condition_and_forecast(p, h, 3.5)
  expect_equal(out[["mean"]], sum(c(1, 3.5) * p$beta) + sum(row * effects))
  expect_equal(out[["sd"]], sqrt(drop(row %*% posterior %*% row) + p$sigma^2))
  expect_equal(out[["slope_mean"]], p$beta[2] + effects[2] + effects[4])
  expect_equal(out[["slope_sd"]], sqrt(sum(posterior[c(2, 4), c(2, 4)])))
})

test_that("conditioning agrees with lme4's own estimates for patients in the fit", {
  set.seed(4)
  d <- simulate_exams(simulation_scenarios()$base, 150)
  f <- fit_population(d, "M3", model_config())
  own <- stats::predict(f$fit, newdata = data.frame(patient_id = "p1", eye_id = "p1:1", t = 12))
  h <- d[d$patient_id == "p1", ]
  out <- condition_and_forecast(f$parameters, exams(h$t, h$y, h$eye_id == "p1:1"), 12)
  expect_equal(out[["mean"]], unname(own), tolerance = 1e-6)
})

test_that("simulated new patients follow the stated distribution", {
  set.seed(5)
  s <- simulation_scenarios()$base
  parts <- split_last_exam(simulate_exams(s, 4000))
  out <- forecast_mixed(true_parameters(s), parts$landmarks, parts$history)
  z <- (parts$truth - out$mean) / out$sd
  expect_lt(abs(mean(z)), 0.05)
  expect_lt(abs(stats::sd(z) - 1), 0.03)
})

test_that("with no history the forecast is the population forecast", {
  p <- make_parameters()
  out <- condition_and_forecast(p, exams(numeric(), numeric(), logical()), 2)
  expect_equal(out[["mean"]], -6 - 0.6)
  expect_equal(out[["sd"]]^2, sum(c(1, 2) %*% (p$patient + p$eye) * c(1, 2)) + 1.3^2)
  expect_gt(out[["sd_with_beta"]], out[["sd"]])
})

test_that("M0 and M1 match lm, including the textbook interval", {
  h <- data.frame(eye_id = "a:R", patient_id = "a", t = c(0, 1, 2.5, 3), y = c(-4, -5, -4.5, -7), same_eye = TRUE, age_years = 60)
  l <- data.frame(eye_id = "a:R", patient_id = "a", landmark_t = 3, target_t = 5, landmark_age = 60)
  out <- forecast_simple(l, h, h, "b")
  fit <- stats::predict(stats::lm(y ~ t, h), data.frame(t = 5), interval = "prediction")
  m1 <- out[out$model == "M1", ]
  expect_equal(m1$mean, fit[[1, "fit"]])
  expect_equal(m1$mean + stats::qt(0.975, m1$df_own) * m1$sd_own, fit[[1, "upr"]])
  expect_equal(out$mean[out$model == "M0"], mean(h$y))
})
