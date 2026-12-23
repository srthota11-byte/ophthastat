# Every test injects a leak, or changes a value the model must not see.
problem <- function() {
  set.seed(9)
  exams <- simulate_exams(simulation_scenarios()$base, 40)
  parts <- split_last_exam(exams)
  parts$history$eye_id <- as.character(parts$history$eye_id)
  list(
    exams = exams, tasks = cbind(task = "min3", parts$landmarks), histories = cbind(task = "min3", parts$history),
    folds = data.frame(patient_id = unique(exams$patient_id), fold = rep(1:4, 10))
  )
}

run_fold <- function(p) {
  out <- cross_validate_fold(p$exams, p$tasks, p$histories, p$folds, 1, model_config(), c("M2", "M3"))
  out$predictions[order(out$predictions$model, out$predictions$use, out$predictions$eye_id), ]
}

test_that("changing the held-out patients' future changes none of their forecasts", {
  p <- problem()
  before <- run_fold(p)
  held <- p$folds$patient_id[p$folds$fold == 1]
  future <- !duplicated(p$exams$eye_id, fromLast = TRUE) & p$exams$patient_id %in% held
  p$exams$y[future] <- 99
  expect_identical(run_fold(p), before)
  # The check can fail: the same change in a training patient does move the forecasts.
  p$exams$y[!duplicated(p$exams$eye_id, fromLast = TRUE)] <- 99
  expect_false(isTRUE(all.equal(run_fold(p)$mean, before$mean)))
})

test_that("a validation patient in the training set is refused", {
  p <- problem()
  l <- p$tasks[1, ]
  h <- p$histories[p$histories$eye_id == l$eye_id, ]
  expect_error(forecast_mixed(make_parameters(training_patients = l$patient_id), l, h), "both training and prediction")
  expect_error(forecast_simple(l, h, h, l$patient_id), "both training and prediction")
  expect_error(forecast_mixed(make_parameters(training_patients = character()), l, h), "who they came from")
})

test_that("history after the landmark is refused, in either eye", {
  p <- problem()
  l <- p$tasks[1, ]
  h <- p$histories[p$histories$eye_id == l$eye_id, ]
  late <- transform(h[1, ], t = l$landmark_t + 0.01)
  expect_error(forecast_mixed(make_parameters(), l, rbind(h, late)), "postdate their landmark")
  other <- transform(h[1, ], same_eye = FALSE, age_years = l$landmark_age + 0.01)
  expect_error(forecast_mixed(make_parameters(), l, rbind(h, other)), "other-eye rows postdate")
})

test_that("a target value in the input is refused", {
  p <- problem()
  l <- p$tasks[1, ]
  h <- p$histories[p$histories$eye_id == l$eye_id, ]
  expect_error(forecast_mixed(make_parameters(), cbind(l, target_mtd_db = -5), h), "target values")
})

test_that("the main forecast ignores the other eye and the secondary one uses it", {
  p <- problem()
  l <- p$tasks[1, ]
  h <- p$histories[p$histories$eye_id == l$eye_id, ]
  with_other <- function(value) rbind(h, transform(h, same_eye = FALSE, y = value))
  main <- function(y) forecast_mixed(make_parameters(), l, with_other(y))$mean
  secondary <- function(y) forecast_mixed(make_parameters(), l, with_other(y), "both_eyes")$mean
  expect_identical(main(-2), main(-20))
  expect_gt(secondary(-2), secondary(-20))
})
