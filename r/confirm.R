# Rscript r/confirm.R prepare|predict <project folder> <work folder> [warmup sampling]
# prepare: fits the population models of H1, H2 and H3 on development patients.
# predict: forecasts new patients from stored models. The work folder holds no outcome.
# "ophthastat confirm" writes the inputs and reads the output. The last two numbers shorten the
# sampling; Python passes them only for the rehearsal of a model that does not converge.
arguments <- commandArgs(trailingOnly = TRUE)
step <- arguments[1]
root <- normalizePath(arguments[2])
work <- normalizePath(arguments[3])
if (requireNamespace("pkgload", quietly = TRUE)) {
  pkgload::load_all(file.path(root, "r", "ophthastat"), quiet = TRUE)
} else {
  library(ophthastat)
}
options(cmdstanr_warn_inits = FALSE)
read_config <- function(name) yaml::read_yaml(file.path(root, "config", paste0(name, ".yaml")))
population <- read_config("models")
bayes <- read_config("bayesian_models")
risk <- read_config("risk_models")
input <- function(name) as.data.frame(arrow::read_parquet(file.path(work, "inputs", paste0(name, ".parquet"))))
write <- function(data, name) {
  row.names(data) <- NULL
  arrow::write_parquet(data, file.path(work, paste0(name, ".parquet")))
}
keep <- function(object, name) saveRDS(object, file.path(work, "models", paste0(name, ".rds")))
stored <- function(name) {
  path <- file.path(work, "models", paste0(name, ".rds"))
  if (file.exists(path)) readRDS(path)
}

if (step == "prepare") {
  exams <- input("exams")
  eyes <- input("risk_eyes")
  status <- list()
  add <- function(model, usable, attempts, ...) {
    said <- if ("messages" %in% names(attempts)) attempts$messages else ""
    status[[length(status) + 1]] <<- data.frame(model = model, usable = usable, attempts = nrow(attempts), ...,
      messages = paste(said[nzchar(said)], collapse = " | "))
  }

  m3 <- fit_population(exams, "M3", population)
  p <- m3$parameters
  add("M3_lme4", !is.null(p), m3$attempts, simplification = if (is.null(p)) NA else p$level, singular = if (is.null(p)) NA else p$singular)
  if (!is.null(p)) {
    p$training_patients <- NULL # patients are listed apart, so that model files hold none
    keep(p, "M3_lme4")
    write(data.frame(quantity = names(parameter_vector(p)), value = unname(parameter_vector(p))), "M3_lme4")
  }

  if (as.character(cmdstanr::cmdstan_version()) != bayes$cmdstan) stop("CmdStan ", bayes$cmdstan, " is required", call. = FALSE)
  if (length(arguments) > 3) {
    bayes$sampling$main[c("warmup", "sampling")] <- as.list(as.integer(arguments[4:5]))
  }
  models <- list(core = stan_model(root, "core", Sys.getenv("OPHTHASTAT_STAN_BUILD", file.path(root, "scratch", "stan"))))
  priors <- prior_values(bayes)
  for (m in c("M3", "M4")) {
    fit <- fit_checked(models, exams, m, priors, bayes, bayes$seeds$fit + match(m, c("M3", "M4"))) # as in Phase 3
    last <- utils::tail(fit$attempts, 1)
    earlier <- file.path(root, "artifacts", "phase3", "r", paste0("fit_", m, ".rds"))
    same <- if (file.exists(earlier) && !fit$failed) identical(population_draws(readRDS(earlier)), population_draws(fit)) else NA
    add(paste0(m, "_stan"), fit$ok, fit$attempts, divergences = last$divergences, highest_rhat = last$highest_rhat,
      lowest_ess = min(last$lowest_ess_bulk, last$lowest_ess_tail), same_draws_as_phase3 = same)
    if (fit$ok) keep(population_draws(fit, bayes$forecast$draws), paste0(m, "_stan"))
  }

  h3 <- fit_risk(eyes, unlist(risk$models$H3), risk)
  p <- h3$parameters
  add("H3", !is.null(p), h3$attempts, singular = if (is.null(p)) NA else p$singular)
  if (!is.null(p)) {
    p$training_patients <- NULL
    keep(p, "H3")
    write(risk_row(utils::modifyList(p, list(training_patients = unique(eyes$patient_id)))), "H3")
  }
  write(bind_rows(status), "status")
  packages <- c("cmdstanr", "posterior", "lme4", "Matrix", "minqa", "nloptr", "arrow", "yaml")
  write(data.frame(item = c("R", "platform", "BLAS", "CmdStan", packages), value = c(as.character(getRversion()), R.version$platform,
    basename(sessionInfo()$BLAS), as.character(cmdstanr::cmdstan_version()), vapply(packages, function(p) as.character(utils::packageVersion(p)), ""))), "versions")
}

if (step == "predict") {
  settings <- read_config("protected_evaluation")
  dir.create(file.path(work, "predictions"), showWarnings = FALSE)
  trained <- input("training_patients")
  of <- function(cohort) trained$patient_id[trained$cohort == cohort]
  landmarks <- input("landmarks")
  landmarks <- landmarks[order(landmarks$eye_id), ]
  history <- input("history")

  point <- forecast_simple(landmarks, history, input("training_history"), of("forecasting"))[c("model", "eye_id", "patient_id", "mean", "sd")]
  p <- stored("M3_lme4")
  if (!is.null(p)) {
    p$training_patients <- of("forecasting")
    point <- rbind(point, cbind(model = "M3", forecast_mixed(p, landmarks, history)[c("eye_id", "patient_id", "mean", "sd")]))
  }
  write(point, "predictions/point_forecasts")

  draws <- lapply(c(M3 = "M3_stan", M4 = "M4_stan"), stored)
  if (!any(vapply(draws, is.null, TRUE))) {
    write(do.call(rbind, lapply(names(draws), function(m) {
      set.seed(settings$seeds$h2_forecasts)
      cbind(model = m, forecast_bayes(draws[[m]], of("forecasting"), landmarks, history)$components)
    })), "predictions/distributions")
  }

  p <- stored("H3")
  baseline <- input("baseline")
  if (!is.null(p) && !anyNA(baseline[p$predictors])) {
    p$training_patients <- of("risk")
    write(predict_risk(p, baseline[order(baseline$eye_id), ]), "predictions/slopes")
  }
}
