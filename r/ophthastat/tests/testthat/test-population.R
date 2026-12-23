test_that("nlme and lme4 agree on the full model", {
  set.seed(6)
  d <- simulate_exams(simulation_scenarios()$base, 300)
  f <- fit_population(d, "M3", model_config())
  other <- fit_nlme(d)
  expect_equal(f$parameters$step, "full")
  expect_lt(abs(f$parameters$beta[2] - other[["slope_db_per_year"]]), 0.001)
  expect_equal(as.numeric(stats::logLik(f$fit)), other[["reml_log_likelihood"]], tolerance = 1e-6)
})

test_that("the planned order of simplification is followed and every attempt is kept", {
  set.seed(7)
  s <- utils::modifyList(simulation_scenarios()$base, list(patients = 60, eye = matrix(c(6, 0, 0, 0), 2)))
  f <- fit_population(simulate_exams(s), "M3", model_config())
  expect_gt(nrow(f$attempts), 1)
  expect_equal(unique(f$attempts$level), seq(0, f$parameters$level))
  expect_true(all(f$attempts$singular[f$attempts$level < f$parameters$level] | !f$attempts$converged[f$attempts$level < f$parameters$level]))
})

test_that("the formulas are the ones in the plan", {
  written <- vapply(model_config()$ladder, function(s) deparse1(model_formula(1, s)), "")
  expect_equal(written, c(
    "y ~ t + (1 + t | patient_id) + (1 + t | eye_id)", "y ~ t + (1 + t | patient_id) + (1 + t || eye_id)",
    "y ~ t + (1 + t || patient_id) + (1 + t || eye_id)", "y ~ t + (1 + t || patient_id) + (1 | eye_id)"
  ))
  expect_equal(deparse1(model_formula(1, model_config()$eye_intercept_only)), "y ~ t + (1 | eye_id)")
})

test_that("a fit that cannot run is recorded, not hidden", {
  d <- data.frame(patient_id = c("a", "b"), eye_id = c("a:R", "b:R"), t = 0:1, y = c(-3, -4))
  f <- fit_population(d, "M3", model_config())
  expect_null(f$parameters)
  expect_equal(nrow(f$attempts), 8)
  expect_true(all(grepl("error", f$attempts$messages)))
})

test_that("correlations removed by the simplification come back as zero covariance", {
  set.seed(8)
  step <- list(patient = "1 + t || ", eye = "1")
  d <- simulate_exams(simulation_scenarios()$base, 80)
  p <- extract_parameters(lme4::lmer(model_formula(1, step), d), "M3", 1)
  expect_equal(p$patient[1, 2], 0)
  expect_gt(p$patient[1, 1], p$patient[2, 2])
  expect_equal(p$eye[2, 2], 0)
})
