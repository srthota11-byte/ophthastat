# Rscript r/phase3.R <step> <project folder> <scale>
# "ophthastat phase3" runs the steps in order. scale below 1 shortens a quick trial.
arguments <- commandArgs(trailingOnly = TRUE)
step <- arguments[1]
root <- normalizePath(arguments[2])
scale <- if (length(arguments) > 2) as.numeric(arguments[3]) else 1
if (requireNamespace("pkgload", quietly = TRUE)) {
  pkgload::load_all(file.path(root, "r", "ophthastat"), quiet = TRUE)
} else {
  library(ophthastat)
}
options(cmdstanr_warn_inits = FALSE)
settings <- yaml::read_yaml(file.path(root, "config", "bayesian_models.yaml"))
config <- yaml::read_yaml(file.path(root, "config", "models.yaml"))
artifacts <- Sys.getenv("OPHTHASTAT_ARTIFACTS", file.path(root, "artifacts"))
folder <- file.path(artifacts, "phase3")
build <- Sys.getenv("OPHTHASTAT_STAN_BUILD", file.path(root, "scratch", "stan"))
input <- function(name) as.data.frame(arrow::read_parquet(file.path(folder, "inputs", paste0(name, ".parquet"))))
write <- function(data, name) {
  path <- file.path(folder, "r", paste0(name, ".parquet"))
  dir.create(dirname(path), recursive = TRUE, showWarnings = FALSE)
  row.names(data) <- NULL
  arrow::write_parquet(data, path)
}
keep <- function(object, name) {
  dir.create(file.path(folder, "r"), recursive = TRUE, showWarnings = FALSE)
  saveRDS(object, file.path(folder, "r", paste0(name, ".rds")))
}
fewer <- function(n, least = 2) max(least, round(n * scale))
if (scale < 1) {
  for (k in names(settings$sampling)) settings$sampling[[k]][c("warmup", "sampling")] <- list(300, 300)
  settings$interpretation$ess_above <- 20
  settings$interpretation$rhat_below <- 1.2
}
if (as.character(cmdstanr::cmdstan_version()) != settings$cmdstan) stop("CmdStan ", settings$cmdstan, " is required, found ", cmdstanr::cmdstan_version(), call. = FALSE)
priors <- prior_values(settings)
clock <- proc.time()[["elapsed"]]
models <- list(core = stan_model(root, "core", build), flexible = stan_model(root, "flexible", build))
compile_seconds <- proc.time()[["elapsed"]] - clock
development <- function() {
  exams <- input("exams")
  assert_development(root, exams)
  exams
}
run <- function(jobs, f) bind_rows(over(jobs, f))

if (step == "versions") {
  packages <- c("cmdstanr", "posterior", "lme4", "Matrix", "arrow")
  write(data.frame(item = c("R", "CmdStan", "compiler", packages), value = c(R.version.string, as.character(cmdstanr::cmdstan_version()),
    tryCatch(system2(system2("make", c("-s", "-C", cmdstanr::cmdstan_path(), "print-CXX"), stdout = TRUE) |> sub(pattern = ".*= *", replacement = ""), "--version", stdout = TRUE)[1], error = function(e) NA, warning = function(w) NA),
    vapply(packages, function(p) as.character(utils::packageVersion(p)), ""))), "versions")
}

if (step == "benchmark") {
  rows <- list()
  time_fit <- function(label, model, data, chains = 4, cores = 4, variables = NULL) {
    rule <- settings$sampling$main
    rule$chains <- chains
    used <- peak_memory(function() sample_posterior(model, data, rule, settings$seeds$benchmark, variables, cores))
    fit <- used$value
    v <- fit_verdict(fit, settings$interpretation)
    rows[[length(rows) + 1]] <<- cbind(label, chains = chains, cores = cores, warmup_seconds = fit$warmup_seconds, sampling_seconds = fit$sampling_seconds, v,
      ess_per_second = v$lowest_ess_bulk / fit$seconds, leapfrog_mean = mean(fit$sampler[, , "n_leapfrog__"]),
      peak_memory_mb_all_chains = used$megabytes, peak_memory_mb_r = sum(gc()[, 6]))
  }
  latent <- stan_model(root, "latent", build)
  label <- function(data, d, model, form) data.frame(data = data, patients = length(unique(d$patient_id)), eyes = length(unique(d$eye_id)), exams = nrow(d), model = model, form = form)
  s <- recovery_scenario(settings, "skewed")
  for (n in unique(c(50, if (scale == 1) c(200, 1400)))) {
    set.seed(settings$seeds$benchmark + n)
    d <- simulate_outcomes(simulate_design(n), s$p)
    for (m in c("M3", "M4")) time_fit(label("synthetic", d, m, "effects integrated out"), models$core, core_data(eye_lines(d), m == "M4", priors))
    if (n <= 200) for (centred in 1:0) time_fit(label("synthetic", d, "M3", c("non-centred effects", "centred effects")[centred + 1]), latent, latent_data(d, centred, priors), variables = core_parameters)
    if (n <= 200) for (m in c("M4", "M5")) time_fit(label("synthetic", d, m, "effects sampled, adapted coordinates"), models$flexible, flexible_data(d, m, priors), variables = interpreted(m))
  }
  exams <- development()
  ids <- input("subset")$patient_id
  part <- exams[exams$patient_id %in% ids, ]
  for (m in c("M3", "M4")) time_fit(label("development subset", part, m, "effects integrated out"), models$core, core_data(eye_lines(part), m == "M4", priors))
  time_fit(label("development subset", part, "M5", "effects sampled, adapted coordinates"), models$flexible, flexible_data(part, "M5", priors), variables = interpreted("M5"))
  if (scale == 1) {
    for (m in c("M3", "M4")) {
      time_fit(label("all development patients", exams, m, "effects integrated out"), models$core, core_data(eye_lines(exams), m == "M4", priors))
    }
    time_fit(label("all development patients", exams, "M3", "effects integrated out"), models$core, core_data(eye_lines(exams), FALSE, priors), chains = 4, cores = 1)
  }
  out <- do.call(rbind, rows)
  out$compile_seconds <- compile_seconds
  write(out, "benchmark")
}

if (step == "prior") {
  jobs <- expand.grid(i = seq_len(fewer(settings$prior_predictive$data_sets, 20)), model = c("M3", "M4", "M5"), stringsAsFactors = FALSE)
  write(run(split(jobs, seq_len(nrow(jobs)) %% 40), function(j) bind_rows(Map(function(m, i) prior_data_set(m, i, priors, settings), j$model, j$i))), "prior_predictive")
  # A few made-up patients per model for the figure
  write(bind_rows(lapply(c("M3", "M4"), function(m) bind_rows(lapply(1:60, function(i) {
    set.seed(settings$seeds$prior + 500000L + i)
    p <- draw_prior(priors, m)
    cbind(model = m, data_set = i, simulate_outcomes(simulate_design(1), p)[c("eye_id", "t", "y")])
  })))), "prior_trajectories")
}

if (step == "sbc") {
  for (m in names(settings$sbc$models)) {
    write(run(seq_len(fewer(settings$sbc$models[[m]], 4)), function(i) sbc_once(m, i, models, priors, settings)), paste0("sbc_", m))
  }
}

if (step == "recovery") {
  jobs <- expand.grid(i = seq_len(fewer(settings$recovery$replicates)), scenario = names(settings$recovery$scenarios), stringsAsFactors = FALSE)
  write(run(seq_len(nrow(jobs)), function(k) recover_once(jobs$scenario[k], jobs$i[k], models, priors, settings)), "recovery")
  write(bind_rows(lapply(names(settings$recovery$scenarios), function(n) data.frame(scenario = n, true_summaries(recovery_scenario(settings, n)$p)))), "recovery_truth")
}

if (step == "slopes") {
  if (scale < 1) settings$slope_recovery[c("train_patients", "test_patients")] <- list(100, 60)
  done <- lapply(settings$slope_recovery$scenarios, compare_slopes, models = models, priors = priors, settings = settings, config = config)
  write(bind_rows(lapply(done, `[[`, "slopes")), "slopes")
  write(bind_rows(lapply(done, `[[`, "attempts")), "slopes_attempts")
}

# Fits to all development patients, with predictive checks. Used for M3, M4 and later models.
fit_everyone <- function(names, label, subset = FALSE) {
  exams <- development()
  if (subset) exams <- exams[exams$patient_id %in% input("subset")$patient_id, ]
  parts <- lapply(stats::setNames(names, names), function(m) {
    fit <- fit_checked(models, exams, m, priors, settings, settings$seeds$fit + match(m, c("M3", "M4", "M5", "M5_tails", "M5_visit", "M4_tails", "M4_visit")))
    keep(fit, paste0("fit_", m))
    if (fit$failed) return(list(attempts = fit$attempts))
    rule <- settings$predictive_checks
    rule$data_sets <- fewer(rule$data_sets, 20)
    draws <- population_draws(fit)
    list(attempts = fit$attempts, parameters = cbind(model = m, parameter_diagnostics(fit$draws)),
      checks = cbind(model = m, check_predictions(exams, draws, rule, settings$seeds$predictive)),
      draws = cbind(model = m, derived_draws(draws)))
  })
  for (what in c("attempts", "parameters", "checks", "draws")) write(bind_rows(lapply(parts, `[[`, what)), paste0(label, "_", what))
}
if (step == "fit") fit_everyone(c("M3", "M4"), "full")
if (step == "fit_m5") fit_everyone("M5", "m5")
if (step == "fit_extensions") fit_everyone(c("M5_tails", "M5_visit"), "extensions", subset = TRUE)

crossval <- function(names, label, repeats, priors, tasks_used, full = FALSE, training_patients = NULL) {
  exams <- development()
  tasks <- input("tasks")
  histories <- input("histories")
  folds <- input("folds")
  tasks <- tasks[tasks$task %in% tasks_used, ]
  for (m in names) for (r in repeats) {
    use <- folds[folds$repeat_id == r, ]
    wanted <- if (r == 1) tasks else tasks[tasks$task == "min3", ]
    parts <- lapply(sort(unique(use$fold)), function(f) {
      bayes_fold(models, exams, wanted, histories, use, f, m, priors, settings, settings$seeds$crossval + 10000L * r, full && r == 1, training_patients)
    })
    for (what in c("attempts", "components", "slopes", "parameters")) {
      write(cbind(repeat_id = r, bind_rows(lapply(parts, `[[`, what))), paste0(label, "/", m, "_", r, "_", what))
    }
    cat("   ", label, m, "fold assignment", r, "done\n")
  }
}
if (step == "crossval") crossval(c("M3", "M4"), "crossval", seq_len(settings$forecast$repeats), priors, unlist(settings$forecast$tasks), TRUE)
# M5 is too slow for every training patient, so M4 is refitted to the same smaller sets beside it.
smaller <- if (scale < 1) 150L else settings$flexible_training_patients
if (step == "crossval_m5") crossval(c("M4", "M5"), "crossval_subset", 1, priors, "min3", training_patients = smaller)
if (step == "crossval_extensions") crossval("M5_tails", "crossval_subset", 1, priors, "min3", training_patients = smaller)

if (step == "sensitivity") {
  exams <- development()
  conditions <- c(list(main = list()), settings$sensitivity$full)
  rows <- attempts <- list()
  for (n in names(conditions)) for (m in c("M3", "M4")) {
    if (m == "M3" && grepl("skew", n)) next
    fit <- fit_checked(models, exams, m, prior_values(settings, conditions[[n]]), settings, settings$seeds$sensitivity)
    attempts[[length(attempts) + 1]] <- cbind(condition = n, fit$attempts)
    if (fit$failed) next
    s <- summarise_draws_table(derived_draws(population_draws(fit)))
    rows[[length(rows) + 1]] <- cbind(condition = n, model = m, s)
  }
  write(bind_rows(rows), "sensitivity")
  write(bind_rows(attempts), "sensitivity_attempts")
  for (n in names(settings$sensitivity$crossval)) {
    crossval(c("M3", "M4"), paste0("crossval_", gsub("[^a-z0-9]+", "_", n)), 1, prior_values(settings, settings$sensitivity$crossval[[n]]), "min3")
  }
}

if (step == "sensitivity_m5") {
  exams <- development()
  exams <- exams[exams$patient_id %in% input("subset")$patient_id, ]
  conditions <- c(list(main = list()), settings$sensitivity$learning)
  done <- lapply(names(conditions), function(n) {
    fit <- fit_checked(models, exams, "M5", prior_values(settings, conditions[[n]]), settings, settings$seeds$sensitivity + 50L)
    list(attempts = cbind(condition = n, fit$attempts), rows = if (!fit$failed) cbind(condition = n, model = "M5", summarise_draws_table(derived_draws(population_draws(fit)))))
  })
  write(bind_rows(lapply(done, `[[`, "rows")), "sensitivity_m5")
  write(bind_rows(lapply(done, `[[`, "attempts")), "sensitivity_m5_attempts")
}

if (step == "grape") {
  biomarker <- yaml::read_yaml(file.path(root, "config", "biomarker_models.yaml"))
  exams <- input("grape")
  predictors <- c("rnfl", "age", "iop")
  estimates <- variances <- attempts <- list()
  conditions <- c(list(main = list()), settings$grape$conditions)
  for (n in names(conditions)) for (later in c(FALSE, TRUE)) for (use_data in c(TRUE, FALSE)) {
    if (!use_data && n != "main") next
    fit <- sample_posterior(models$core, grape_data(exams, predictors, settings, conditions[[n]], later, use_data), settings$sampling$main, settings$seeds$grape, NULL, 4)
    label <- data.frame(condition = n, exams = if (later) "later exams" else "all exams", source = if (use_data) "posterior" else "prior")
    attempts[[length(attempts) + 1]] <- cbind(label, fit_verdict(fit, settings$interpretation))
    estimates[[length(estimates) + 1]] <- cbind(label, summarise_draws_table(grape_estimands(fit$draws, later)))
    d <- parameter_diagnostics(fit$draws)
    variances[[length(variances) + 1]] <- cbind(label, d[grepl("tau|rho|sigma|gamma", d$quantity), ])
    if (n == "main" && use_data) write(cbind(label, grape_estimands(fit$draws, later)), if (later) "grape_draws_later" else "grape_draws")
  }
  write(bind_rows(estimates), "grape_estimates")
  write(bind_rows(variances), "grape_variances")
  write(bind_rows(attempts), "grape_attempts")
  design <- exams[c("patient_id", "eye_id", "visit", "t")]
  write(run(seq_len(fewer(settings$grape$replicates, 4)), function(i) grape_recover_once(i, models, design, settings, biomarker)), "grape_recovery")
}

if (step == "pointwise") {
  model <- stan_model(root, "pointwise", build)
  rule <- settings$pointwise$sampling
  if (scale < 1) rule[c("warmup", "sampling")] <- list(150, 150)
  # A made-up data set first: does the censored model return its known values?
  s <- settings$pointwise$synthetic
  if (scale < 1) s$patients <- 10
  set.seed(settings$seeds$pointwise)
  made <- simulate_pointwise(s$truth, s$patients, s$locations, s$exams)
  real <- input("points")
  assert_development(root, real)
  done <- list(attempts = list(), parameters = list(), slopes = list())
  for (source in c("synthetic", "development")) for (censored in c(TRUE, FALSE)) {
    points <- if (source == "synthetic") made else real
    fit <- fit_pointwise(model, points, censored, rule, settings$seeds$pointwise)
    label <- data.frame(source = source, model = if (censored) "M6" else "M6 without censoring")
    done$attempts[[length(done$attempts) + 1]] <- cbind(label, fit$size, fit_verdict(fit, settings$interpretation), warmup_seconds = fit$warmup_seconds, sampling_seconds = fit$sampling_seconds)
    d <- parameter_diagnostics(fit$draws)
    slopes <- grepl("^slope", d$quantity)
    p <- d[!slopes, ]
    truth <- c(s$truth$level, s$truth$rate, s$truth$tau_patient1, s$truth$tau_patient2, s$truth$tau_eye1, s$truth$tau_eye2, s$truth$tau_region, s$truth$tau_location, s$truth$tau_visit, s$truth$sigma)
    done$parameters[[length(done$parameters) + 1]] <- cbind(label, p, truth = if (source == "synthetic") truth else NA)
    rows <- cbind(label, eye_id = fit$eyes, d[slopes, ])
    rows$truth <- if (source == "synthetic") unname(attr(made, "slope")[fit$eyes]) else NA
    done$slopes[[length(done$slopes) + 1]] <- rows
  }
  for (what in names(done)) write(bind_rows(done[[what]]), paste0("pointwise_", what))
}
