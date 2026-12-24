# Rscript r/phase2.R <step> <project folder> [replicates]
# Steps: simulate, crossval, full. "ophthastat phase2" runs them in order.
arguments <- commandArgs(trailingOnly = TRUE)
step <- arguments[1]
root <- normalizePath(arguments[2])
if (requireNamespace("pkgload", quietly = TRUE)) {
  pkgload::load_all(file.path(root, "r", "ophthastat"), quiet = TRUE)
} else {
  library(ophthastat)
}
config <- yaml::read_yaml(file.path(root, "config", "models.yaml"))
folder <- file.path(Sys.getenv("OPHTHASTAT_ARTIFACTS", file.path(root, "artifacts")), "phase2")
read <- function(name) as.data.frame(arrow::read_parquet(file.path(folder, "inputs", paste0(name, ".parquet"))))
write <- function(data, name) {
  path <- file.path(folder, "r", paste0(name, ".parquet"))
  dir.create(dirname(path), recursive = TRUE, showWarnings = FALSE)
  arrow::write_parquet(data, path)
}
versions <- function() {
  packages <- c("lme4", "nlme", "Matrix", "minqa", "nloptr", "reformulas", "arrow", "yaml")
  data.frame(
    item = c("R", "platform", "BLAS", packages),
    value = c(R.version.string, R.version$platform, basename(sessionInfo()$BLAS), vapply(packages, function(p) as.character(utils::packageVersion(p)), ""))
  )
}
write(versions(), "versions")

if (step == "simulate") {
  replicates <- if (length(arguments) > 2) as.integer(arguments[3]) else config$simulation$replicates
  jobs <- expand.grid(replicate = seq_len(replicates), scenario = names(simulation_scenarios()), stringsAsFactors = FALSE)
  chunks <- split(seq_len(nrow(jobs)), ceiling(seq_len(nrow(jobs)) / 25))
  done <- over(chunks, function(rows) bind_rows(lapply(rows, function(i) simulate_once(jobs$scenario[i], jobs$replicate[i], config))))
  write(bind_rows(done), "simulation")
  size <- if (replicates < 100) 200 else 5000
  write(bind_rows(over(c("base", "high_noise", "skewed_slopes"), simulate_slope_recovery, config = config, patients = size)), "simulated_slopes")
  # A data set that Python fits as well, so three implementations see the same numbers.
  set.seed(config$simulation$seed)
  shared <- simulate_exams(simulation_scenarios()$base, 600)
  attr(shared, "truth") <- NULL
  write(shared, "shared_exams")
  fit <- fit_population(shared, "M3", config)
  p <- fit$parameters
  mine <- c(parameter_vector(p), slope_se = sqrt(p$beta_covariance[2, 2]), reml_log_likelihood = as.numeric(stats::logLik(fit$fit)))
  write(data.frame(quantity = names(mine), lme4 = mine, nlme = fit_nlme(shared)[names(mine)]), "shared_fits")
}

if (step == "crossval") {
  exams <- read("exams")
  assert_development(root, exams)
  tasks <- read("tasks")
  histories <- read("histories")
  folds <- read("folds")
  linked <- read("linked")$patient_id
  jobs <- unique(folds[c("repeat_id", "fold")])
  jobs$variant <- "main"
  jobs <- rbind(jobs, transform(jobs[jobs$repeat_id == 1, ], variant = "linked_removed"))
  done <- over(seq_len(nrow(jobs)), function(i) {
    job <- jobs[i, ]
    use <- folds[folds$repeat_id == job$repeat_id, ]
    first <- job$repeat_id == 1 && job$variant == "main"
    if (job$variant == "linked_removed") use <- use[!use$patient_id %in% linked, ]
    wanted <- if (first) tasks else tasks[tasks$task == "min3" & tasks$patient_id %in% use$patient_id, ]
    out <- cross_validate_fold(exams, wanted, histories, use, job$fold, config,
      models = if (first) c("M2", "M3", "M7") else c("M2", "M3"), full = first)
    lapply(out, function(d) cbind(repeat_id = job$repeat_id, variant = job$variant, d))
  })
  for (part in c("predictions", "attempts", "parameters")) write(bind_rows(lapply(done, `[[`, part)), part)
}

if (step == "full") {
  exams <- read("exams")
  assert_development(root, exams)
  models <- c(M2 = "M2", M3 = "M3", M7 = "M7")
  fits <- over(models, function(m) fit_population(exams, m, config))
  write(bind_rows(lapply(fits, `[[`, "attempts")), "full_attempts")
  write(bind_rows(lapply(models, function(m) {
    p <- fits[[m]]$parameters
    se <- sqrt(diag(p$beta_covariance))
    data.frame(model = m, step = p$step, singular = p$singular, t(parameter_vector(p)),
      intercept_se = se[1], slope_se = se[2], curvature_se = se[3])
  })), "full_parameters")
  fit <- fits$M3$fit
  p <- fits$M3$parameters
  write(data.frame(exams[c("patient_id", "eye_id", "t", "position", "y")], fitted = stats::fitted(fit), residual = stats::resid(fit)), "residuals")
  effects <- lme4::ranef(fit)
  patient <- effects$patient_id
  eye <- effects$eye_id
  owner <- exams$patient_id[match(rownames(eye), exams$eye_id)]
  column <- function(d, name) if (name %in% names(d)) d[[name]] else rep(0, nrow(d))
  write(data.frame(
    patient_id = owner, eye_id = rownames(eye),
    patient_intercept = column(patient, "(Intercept)")[match(owner, rownames(patient))],
    patient_slope = column(patient, "t")[match(owner, rownames(patient))],
    eye_intercept = column(eye, "(Intercept)"), eye_slope = column(eye, "t")
  ), "effects")
  reference <- tryCatch(fit_nlme(exams), error = function(e) {
    message("nlme failed: ", conditionMessage(e))
    NULL
  })
  mine <- c(parameter_vector(p), slope_se = sqrt(p$beta_covariance[2, 2]), reml_log_likelihood = as.numeric(stats::logLik(fit)))
  write(data.frame(quantity = names(mine), lme4 = mine, nlme = if (is.null(reference)) NA_real_ else reference[names(mine)]), "full_fits")
  # Uncertainty in every parameter: resample patients and refit the accepted structure.
  accepted <- config
  accepted$ladder <- Filter(function(s) s$level == p$level, config$ladder)
  rows <- split(seq_len(nrow(exams)), exams$patient_id)
  boot <- over(seq_len(config$parameter_bootstrap$resamples), function(b) {
    set.seed(config$parameter_bootstrap$seed + b)
    drawn <- sample(names(rows), replace = TRUE)
    index <- unlist(rows[drawn], use.names = FALSE)
    copy <- rep(seq_along(drawn), lengths(rows[drawn]))
    d <- exams[index, c("patient_id", "eye_id", "t", "y")]
    d$patient_id <- paste0(copy, "/", d$patient_id)
    d$eye_id <- paste0(copy, "/", d$eye_id)
    f <- fit_population(d, "M3", accepted)
    if (is.null(f$parameters)) return(data.frame(resample = b, failed = TRUE))
    data.frame(resample = b, failed = FALSE, singular = f$parameters$singular, t(parameter_vector(f$parameters)))
  })
  write(bind_rows(boot), "parameter_bootstrap")
}
