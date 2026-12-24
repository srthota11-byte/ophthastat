# Phase 3. Everything here uses made-up data. Tests that sample need CmdStan and are skipped without it.
root <- normalizePath(file.path(testthat::test_path(), "..", "..", "..", ".."))
bayes_settings <- yaml::read_yaml(file.path(root, "config", "bayesian_models.yaml"))
priors <- prior_values(bayes_settings)
truth <- c(bayes_settings$recovery$base, parameter_defaults["eye_lambda"])

skip_without_posterior <- function() testthat::skip_if_not_installed("posterior")
skip_without_stan <- function() {
  testthat::skip_if_not_installed("cmdstanr")
  testthat::skip_if(inherits(try(cmdstanr::cmdstan_version(), silent = TRUE), "try-error"), "CmdStan is not installed")
}
compiled <- new.env()
stan <- function(name) {
  if (is.null(compiled[[name]])) compiled[[name]] <- stan_model(root, name, Sys.getenv("OPHTHASTAT_STAN_BUILD", file.path(root, "scratch", "stan")))
  compiled[[name]]
}

draws_around <- function(n = 400, ...) {
  p <- utils::modifyList(bayes_settings$recovery$base, list(...))
  as.data.frame(p)[rep(1, n), ]
}

new_eyes <- function(patients = 6, p = truth) split_last_exam(simulate_outcomes(simulate_design(patients, minimum = 4, prefix = "new"), p))

test_that("each eye's line and residual sum of squares match lm", {
  set.seed(1)
  d <- simulate_outcomes(simulate_design(5), truth)
  l <- eye_lines(d)
  for (i in seq_len(nrow(l))) {
    part <- d[d$eye_id == l$eye_id[i], ]
    fit <- lm(y ~ t, part)
    expect_equal(c(l$a_hat[i], l$s_hat[i]), unname(coef(fit)))
    expect_equal(l$rss[i], sum(resid(fit)^2))
    x <- solve(crossprod(cbind(1, part$t)))
    expect_equal(c(l$c11[i], l$c12[i], l$c22[i]), c(x[1, 1], x[1, 2], x[2, 2]))
  }
  expect_error(eye_lines(d[!duplicated(d$eye_id), ]), "fewer than two exam times")
})

test_that("priors match the plan, and changes are applied or refused", {
  expect_equal(priors[c("rate_mean", "rate_sd", "sigma_scale", "slope_sd_scale")], list(rate_mean = -0.3, rate_sd = 0.5, sigma_scale = 2, slope_sd_scale = 0.5))
  wide <- prior_values(bayes_settings, list(multiply = list(rate_sd = 2), set = list(correlation_shape = 1)))
  expect_equal(c(wide$rate_sd, wide$correlation_shape, wide$sigma_scale), c(1, 1, 2))
  expect_error(prior_values(bayes_settings, list(multiply = list(nothing = 2))), "unknown prior")
  set.seed(2)
  p <- do.call(rbind, lapply(1:4000, function(i) as.data.frame(draw_prior(priors, "M4"))))
  expect_equal(mean(p$rate), -0.3, tolerance = 0.1)
  expect_equal(sqrt(mean(p$lambda^2)), 0.5, tolerance = 0.05)
  expect_equal(var(p$rho_eye), 1 / (2 * 2 + 1), tolerance = 0.1)
  expect_true(all(p$sigma > 0))
})

test_that("made-up slopes have the stated mean, spread and direction of skew", {
  set.seed(3)
  p <- utils::modifyList(truth, list(tau_patient2 = 0.15, lambda = 0.4))
  s <- attr(simulate_outcomes(simulate_design(20000), p), "truth")$slope
  known <- true_summaries(p)
  expect_equal(mean(s), -0.3, tolerance = 0.03)
  expect_equal(sd(s), known$total_slope_sd, tolerance = 0.03)
  expect_equal(skewness(s), known$skewness, tolerance = 0.1)
  expect_lt(known$skewness, 0)
  expect_equal(mean(s < -1), known$fast_share, tolerance = 0.05)
  expect_equal(fast_share(as.data.frame(p)), known$fast_share, tolerance = 0.01)
})

test_that("without skew, forecasts equal the closed form used for lme4", {
  set.seed(4)
  parts <- new_eyes()
  p <- draws_around(rho_patient = 0.2)
  classic <- make_parameters(beta = c(p$level[1], p$rate[1]), sigma = p$sigma[1],
    patient = with(p[1, ], matrix(c(tau_patient1^2, 0.2 * tau_patient1 * tau_patient2, 0.2 * tau_patient1 * tau_patient2, tau_patient2^2), 2)),
    eye = with(p[1, ], matrix(c(tau_eye1^2, rho_eye * tau_eye1 * tau_eye2, rho_eye * tau_eye1 * tau_eye2, tau_eye2^2), 2)))
  for (use in c("own_eye", "both_eyes")) {
    new <- forecast_bayes(p[1:2, ], "someone else", parts$landmarks, parts$history, use)$components
    old <- forecast_mixed(classic, parts$landmarks, parts$history, use)
    expect_equal(new$mean[new$draw == 1], old$mean, tolerance = 1e-8)
    expect_equal(new$sd[new$draw == 1], old$sd, tolerance = 1e-8)
  }
})

test_that("skewed conditioning agrees with brute force", {
  set.seed(5)
  p <- draws_around(60000, tau_patient2 = 0.15, lambda = 0.5)
  parts <- new_eyes(1)
  own <- parts$history[parts$history$same_eye & parts$history$eye_id == parts$landmarks$eye_id[1], ]
  line <- condition_line(p, eye_lines(own))
  slope <- line$slope + sqrt(line$covariance$c) * rnorm(nrow(p))
  n <- 400000
  q <- p[1, ]
  u <- rnorm(n)
  v <- rnorm(n)
  level <- q$level + q$tau_patient1 * u + q$tau_eye1 * v
  s <- q$rate + q$lambda * (1 - rexp(n)) + q$tau_patient2 * rnorm(n) + q$tau_eye2 * (q$rho_eye * v + sqrt(1 - q$rho_eye^2) * rnorm(n))
  weight <- rowSums(vapply(seq_len(nrow(own)), function(i) dnorm(own$y[i], level + s * own$t[i], q$sigma, log = TRUE), numeric(n)))
  weight <- exp(weight - max(weight))
  expect_equal(mean(slope), weighted.mean(s, weight), tolerance = 0.05)
  expect_equal(mean(slope < -1), weighted.mean(s < -1, weight), tolerance = 0.12)
})

test_that("importance sampling for M5 agrees with the closed form when noise is even", {
  set.seed(6)
  parts <- new_eyes(3)
  p <- draws_around(4000)
  a <- forecast_bayes(p, "someone else", parts$landmarks, parts$history)$slopes
  b <- forecast_bayes(cbind(p, delta = 0, kappa1 = 0, kappa2 = 0), "someone else", parts$landmarks, parts$history, flexible = TRUE, proposals = 100)$slopes
  expect_lt(max(abs(a$slope_mean - b$slope_mean)), 0.04)
  expect_equal(a$slope_sd, b$slope_sd, tolerance = 0.08)
})

test_that("future values cannot reach a forecast", {
  set.seed(7)
  exams <- simulate_outcomes(simulate_design(6, minimum = 4), truth)
  p <- cbind(draws_around(50), delta = 0.1, kappa1 = 0.2, kappa2 = 0)
  forecast <- function(exams, flexible) {
    parts <- split_last_exam(exams)
    set.seed(1)
    forecast_bayes(p, "someone else", parts$landmarks, parts$history, flexible = flexible)$components
  }
  changed <- exams
  changed$y[!duplicated(changed$eye_id, fromLast = TRUE)] <- 99
  for (flexible in c(FALSE, TRUE)) expect_identical(forecast(changed, flexible), forecast(exams, flexible))
  changed$y[!duplicated(changed$eye_id)] <- 0          # a permitted value does move them
  expect_false(identical(forecast(changed, FALSE), forecast(exams, FALSE)))
  parts <- split_last_exam(exams)
  late <- rbind(parts$history, transform(parts$history[1, ], t = 1000))
  expect_error(forecast_bayes(p, "someone else", parts$landmarks, late), "postdate")
  expect_error(forecast_bayes(p, "someone else", cbind(parts$landmarks, target_y = 1), parts$history), "target values")
  expect_error(forecast_bayes(p, parts$landmarks$patient_id[1], parts$landmarks, parts$history), "both training and prediction")
})

test_that("a sample's CRPS matches the normal formula", {
  set.seed(8)
  z <- (1 - 0.3) / 2
  exact <- 2 * (z * (2 * pnorm(z) - 1) + 2 * dnorm(z) - 1 / sqrt(pi))
  expect_equal(crps_sample(rnorm(4e5, 0.3, 2), 1), exact, tolerance = 0.01)
})

made_up_fit <- function(shift = 0, divergent = 0) {
  set.seed(9)
  x <- array(rnorm(4000), c(500, 4, 2), dimnames = list(NULL, NULL, c("a", "b")))
  x[, 1, 1] <- x[, 1, 1] + shift
  s <- array(0, c(500, 4, 3), dimnames = list(NULL, NULL, c("divergent__", "treedepth__", "energy__")))
  s[, , "energy__"] <- rnorm(2000)
  s[1, 1, "divergent__"] <- divergent
  list(failed = FALSE, draws = posterior::as_draws_array(x), sampler = posterior::as_draws_array(s), seconds = 1, max_treedepth = 12)
}

test_that("fits that break the convergence rule are marked as failed", {
  skip_without_posterior()
  rule <- bayes_settings$interpretation
  expect_true(fit_verdict(made_up_fit(), rule)$computation_ok)
  expect_false(fit_verdict(made_up_fit(shift = 1), rule)$computation_ok)
  expect_gt(fit_verdict(made_up_fit(shift = 1), rule)$highest_rhat, 1.01)
  expect_false(fit_verdict(made_up_fit(divergent = 1), rule)$computation_ok)
  crash <- fit_verdict(list(failed = TRUE, seconds = 3), rule)
  expect_false(crash$completed)
  expect_false(crash$computation_ok)
})

test_that("posterior predictive checks pass for the true model and notice a wrong one", {
  set.seed(10)
  p <- utils::modifyList(truth, list(tau_patient2 = 0.15, lambda = 0.6, sigma = 1))
  d <- simulate_outcomes(simulate_design(500, extra = 4), p)
  rule <- list(data_sets = 100, central = 0.99, tolerance = 0.10)
  right <- check_predictions(d, as.data.frame(p)[rep(1, 100), ], rule, 1)
  expect_true(all(right$passed[right$kind == "core"]))
  wrong <- check_predictions(d, as.data.frame(utils::modifyList(p, list(tau_patient2 = sqrt(0.15^2 + 0.6^2), lambda = 0, sigma = 1.5)))[rep(1, 100), ], rule, 1)
  expect_false(wrong$passed[wrong$quantity == "residual_sd"])
  expect_false(wrong$passed[wrong$quantity == "slope_skewness"])
})

test_that("pointwise data keep every value and mark the floor", {
  set.seed(11)
  s <- bayes_settings$pointwise$synthetic
  d <- simulate_pointwise(utils::modifyList(s$truth, list(level = 5)), 4, 10, 5)
  out <- pointwise_data(d)
  expect_equal(out$N + out$C, nrow(d))
  expect_equal(out$C, sum(d$y == 0))
  expect_equal(out$A, 10 * out$E)
  expect_equal(out$V, nrow(unique(d[c("eye_id", "visit")])))
})

test_that("Stan and lme4 agree on M3, and forecasts refuse training patients", {
  skip_without_stan()
  set.seed(12)
  d <- simulate_outcomes(simulate_design(300), truth)
  models <- list(core = stan("core"))
  quick <- bayes_settings
  quick$sampling$main[c("warmup", "sampling")] <- list(500, 500)
  fit <- fit_checked(models, d, "M3", priors, quick, 1, cores = 2, tries = 1)
  p <- colMeans(population_draws(fit))
  classic <- fit_population(d, "M3", model_config())$parameters
  expect_equal(unname(p[["rate"]]), unname(classic$beta[2]), tolerance = 0.07)
  expect_equal(p[["sigma"]], classic$sigma, tolerance = 0.03)
  expect_equal(p[["tau_eye1"]], sqrt(classic$eye[1, 1]), tolerance = 0.05)
  ids <- unique(d$patient_id)
  parts <- split_last_exam(d[d$patient_id %in% ids[1:3], ])
  expect_error(forecast_bayes(population_draws(fit, 50), fit$training_patients, parts$landmarks, parts$history), "both training")
})

test_that("held-out outcomes cannot change a Bayesian fold's forecasts", {
  skip_without_stan()
  set.seed(13)
  d <- simulate_outcomes(simulate_design(60, minimum = 4), truth)
  parts <- split_last_exam(d)
  folds <- data.frame(patient_id = unique(d$patient_id), fold = rep(1:4, 15))
  quick <- bayes_settings
  quick$sampling$main[c("chains", "warmup", "sampling")] <- list(1, 200, 200)
  quick$interpretation$ess_above <- 0
  quick$interpretation$rhat_below <- 2
  quick$forecast$draws <- 50
  run <- function(exams) bayes_fold(list(core = stan("core")), exams, cbind(task = "min3", parts$landmarks), cbind(task = "min3", parts$history),
    folds, 1, "M4", priors, quick, 5)$components
  changed <- d
  held <- changed$patient_id %in% folds$patient_id[folds$fold == 1]
  changed$y[held] <- changed$y[held] + 50
  expect_identical(run(changed), run(d))
  changed$y[!held] <- changed$y[!held] + 5
  expect_false(identical(run(changed), run(d)))
})

test_that("a failing sampler is reported and not hidden", {
  skip_without_stan()
  set.seed(14)
  d <- simulate_outcomes(simulate_design(20), truth)
  broken <- core_data(eye_lines(d), FALSE, priors)
  broken$sigma_scale <- -1
  fit <- sample_posterior(stan("core"), broken, utils::modifyList(bayes_settings$sampling$main, list(chains = 1)), 1, NULL)
  expect_true(fit$failed)
  expect_false(fit_verdict(fit, bayes_settings$interpretation)$completed)
})
