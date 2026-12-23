biomarker_config <- function() {
  yaml::read_yaml(normalizePath(file.path(testthat::test_path(), "..", "..", "..", "..", "config", "biomarker_models.yaml")))
}

# Made-up patients and visit times: most patients have two eyes, visits are unequal.
made_up_design <- function(patients = 128, seed = 3) {
  set.seed(seed)
  eyes <- data.frame(patient_id = c(rep(seq_len(round(patients * 0.85)), each = 2), seq(round(patients * 0.85) + 1, patients)))
  eyes$eye_id <- paste0("e", seq_len(nrow(eyes)))
  eyes$patient_id <- paste0("p", eyes$patient_id)
  row <- rep(seq_len(nrow(eyes)), 3 + stats::rpois(nrow(eyes), 1.3))
  d <- eyes[row, ]
  d$visit <- stats::ave(row, row, FUN = seq_along)
  d$t <- stats::ave(ifelse(d$visit == 1, 0, stats::runif(nrow(d), 0.4, 0.9)), row, FUN = cumsum)
  rownames(d) <- NULL
  d
}

test_that("beta-star is recovered in a large confounded data set and b3 shows the confounding", {
  config <- biomarker_config()
  s <- read_scenarios(config)$confounded
  s$patients <- 6000
  set.seed(1)
  d <- simulate_biomarker(made_up_design(), s)
  e <- all_estimands(d, c("rnfl", "age", "iop"), config, c(star = 0, later = 0))[1, ]
  truth <- scenario_truth(s)
  expect_lt(abs(e$beta_star), 0.025)
  expect_lt(abs(e$b3 - truth$b3), 0.025)
  expect_lt(abs(e$later - truth$later), 0.035)
  expect_gt(e$b3, 0.05)
})

test_that("beta-star is b3 minus gamma times b1", {
  config <- biomarker_config()
  d <- simulate_biomarker(made_up_design(), utils::modifyList(read_scenarios(config)$positive, list(patients = 128)))
  models <- choose_structures(d, c("rnfl", "age", "iop"), utils::modifyList(config, list(structure_rule = "full")))
  e <- point_estimates(models, c("rnfl", "age", "iop"))
  expect_equal(e$beta_star, e$b3 - e$gamma * e$b1)
  blocks <- lme4::VarCorr(models$star$fit)
  total <- as.matrix(blocks$patient_id) + as.matrix(blocks$eye_id)
  expect_equal(e$gamma[1], total[1, 2] / total[1, 1])
  expect_equal(models$star$step$level, 0)
})

test_that("the prespecified covariates are in the model and nothing else is", {
  step <- biomarker_config()$ladder[[1]]
  f <- e1_formula(c("rnfl", "age", "iop"), step)
  expect_setequal(attr(stats::terms(reformulas::nobars(f)), "term.labels"), c("rnfl", "age", "iop", "t", "rnfl:t", "age:t", "iop:t"))
  expect_setequal(vapply(reformulas::findbars(f), function(b) deparse(b[[3]]), ""), c("patient_id", "eye_id"))
})

test_that("a drawn patient keeps both eyes and all visits, and copies are separate patients", {
  d <- made_up_design(40)
  set.seed(4)
  r <- resample_patients(d)
  expect_equal(length(unique(r$patient_id)), 40)
  original <- sub("^[0-9]+/", "", r$patient_id)
  for (copy in unique(r$patient_id)) {
    mine <- r[r$patient_id == copy, ]
    theirs <- d[d$patient_id == original[match(copy, r$patient_id)], ]
    expect_equal(sub("^[0-9]+/", "", mine$eye_id), theirs$eye_id)
    expect_equal(mine$t, theirs$t)
  }
  expect_gt(max(table(unique(data.frame(r$patient_id, original))$original)), 1)
})

test_that("later exams leave out the baseline exam, which becomes a covariate", {
  d <- data.frame(patient_id = "p", eye_id = rep(c("a", "b"), each = 3), visit = rep(1:3, 2), t = rep(0:2, 2), y = c(10, 9, 8, 20, 19, 18))
  one <- later_visits(d)
  expect_equal(one$t, rep(1:2, 2))
  expect_equal(one$y0, rep(c(-5, 5), each = 2))
  two <- later_visits(d, 2)
  expect_equal(two$t, c(2, 2))
  expect_equal(two$y0, c(-5, 5))
})

test_that("the imputation distribution agrees with brute force", {
  config <- biomarker_config()
  p <- list(b = c("(Intercept)" = 20, rnfl = 2, age = -0.5, iop = 0.1, t = -0.3, "rnfl:t" = 0.3, "age:t" = 0, "iop:t" = 0),
    patient = matrix(c(4, 0.2, 0.2, 0.1), 2), eye = matrix(c(3, 0.1, 0.1, 0.1), 2), sigma = 1,
    a = c("(Intercept)" = 0, age = 0.2, iop = 0, cct = 0.1), between = 1.5, within = 0.8)
  d <- data.frame(patient_id = "p", eye_id = rep(c("a", "b"), each = 3), t = rep(c(0, 1, 2), 2),
    y = c(16, 15, 14.5, 22, 22, 21), rnfl = rep(c(NA, 1), each = 3), age = 0.5, iop = 0, cct = rep(c(1, -1), each = 3))
  q <- missing_rnfl(d, p)
  # Normalise prior times likelihood on a fine grid.
  grid <- seq(-12, 12, 0.01)
  centre <- 0.1 + 0.1 + 1.5 / 2.3 * (1 - (0.1 - 0.1))
  prior <- stats::dnorm(grid, centre, sqrt(2.3 - 1.5^2 / 2.3), log = TRUE)
  z <- cbind(1, d$t)
  v <- z %*% p$patient %*% t(z) + outer(d$eye_id, d$eye_id, "==") * (z %*% p$eye %*% t(z)) + diag(6)
  inverse <- solve(v)
  likelihood <- vapply(grid, function(x) {
    r <- d$y - (20 - 0.25 - 0.3 * d$t + ifelse(d$eye_id == "a", x, 1) * (2 + 0.3 * d$t))
    -0.5 * sum(r * (inverse %*% r))
  }, 0)
  w <- exp(prior + likelihood - max(prior + likelihood))
  w <- w / sum(w)
  expect_equal(q$mean, sum(w * grid), tolerance = 1e-4)
  expect_equal(q$covariance[1, 1], sum(w * grid^2) - sum(w * grid)^2, tolerance = 1e-3)
})

test_that("imputation fills only what is missing, one value per eye", {
  config <- biomarker_config()
  s <- utils::modifyList(read_scenarios(config)$missing_rnfl, list(patients = 128))
  set.seed(9)
  d <- simulate_biomarker(made_up_design(), s)
  one <- impute_once(d, config, 2)$data
  known <- !is.na(d$rnfl)
  expect_true(any(!known))
  expect_false(anyNA(one$rnfl))
  expect_equal(one$rnfl[known], d$rnfl[known])
  expect_true(all(tapply(one$rnfl, one$eye_id, function(x) length(unique(x))) == 1))
  expect_equal(one$y, d$y)
})

test_that("Rubin's rules add the variance between data sets", {
  p <- pool(c(1, 2, 3), c(0.5, 0.5, 0.5))
  expect_equal(p$estimate, 2)
  expect_equal(p$se^2, 0.5 + 4 / 3)
})
