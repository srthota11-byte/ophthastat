# Rscript r/phase4a.R <step> <project folder> [share of the replicates]
# Steps: validate, validate_imputation, validate_coverage (synthetic outcomes only), fit (GRAPE) and
# validate_post_hoc (synthetic, with settings close to the GRAPE fit). "ophthastat phase4a" runs them in order.
arguments <- commandArgs(trailingOnly = TRUE)
step <- arguments[1]
root <- normalizePath(arguments[2])
scale <- if (length(arguments) > 2) as.numeric(arguments[3]) else 1
if (requireNamespace("pkgload", quietly = TRUE)) {
  pkgload::load_all(file.path(root, "r", "ophthastat"), quiet = TRUE)
} else {
  library(ophthastat)
}
config <- yaml::read_yaml(file.path(root, "config", "biomarker_models.yaml"))
folder <- file.path(Sys.getenv("OPHTHASTAT_ARTIFACTS", file.path(root, "artifacts")), "phase4a")
read <- function(name) as.data.frame(arrow::read_parquet(file.path(folder, "inputs", paste0(name, ".parquet"))))
write <- function(data, name) {
  path <- file.path(folder, "r", paste0(name, ".parquet"))
  dir.create(dirname(path), recursive = TRUE, showWarnings = FALSE)
  arrow::write_parquet(data, path)
}
size <- function(n, least = 2) max(least, round(n * scale))
in_chunks <- function(jobs, f, width) {
  chunks <- split(seq_len(nrow(jobs)), ceiling(seq_len(nrow(jobs)) / width))
  bind_rows(over(chunks, function(rows) bind_rows(lapply(rows, function(i) f(jobs$scenario[i], jobs$replicate[i])))))
}
packages <- c("lme4", "Matrix", "minqa", "nloptr", "reformulas", "arrow", "yaml")
write(data.frame(item = c("R", "platform", "BLAS", packages), value = c(R.version.string, R.version$platform,
  basename(sessionInfo()$BLAS), vapply(packages, function(p) as.character(utils::packageVersion(p)), ""))), "versions")

if (startsWith(step, "validate")) {
  # Patients, eyes and visit times only. This step never reads an outcome or a predictor.
  design <- read("design")
  stopifnot(identical(sort(names(design)), c("eye_id", "patient_id", "t", "visit")))
  rule <- config$validation
}
if (step == "validate") {
  jobs <- do.call(rbind, lapply(names(rule$scenarios), function(s) {
    n <- rule$scenarios[[s]]$replicates
    data.frame(scenario = s, replicate = seq_len(size(if (is.null(n)) rule$replicates else n)))
  }))
  write(in_chunks(jobs, function(s, i) validate_once(s, i, design, config), 20), "validation")
}
if (step == "validate_imputation") {
  jobs <- expand.grid(replicate = seq_len(size(rule$imputation$replicates)), scenario = unlist(rule$imputation$scenarios), stringsAsFactors = FALSE)
  write(in_chunks(jobs, function(s, i) validate_imputation(s, i, design, config), 2), "validation_imputation")
}
if (step == "validate_coverage") {
  jobs <- expand.grid(replicate = seq_len(size(rule$coverage$replicates)), scenario = unlist(rule$coverage$scenarios), stringsAsFactors = FALSE)
  write(in_chunks(jobs, function(s, i) cover_once(s, i, design, config, rule$coverage$resamples), 2), "validation_coverage")
}

if (step == "validate_post_hoc") {
  extra <- config$post_hoc_validation
  config$validation$seed <- extra$seed
  config$validation$base <- utils::modifyList(rule$base, extra$base)
  config$validation$scenarios <- extra$scenarios
  jobs <- expand.grid(replicate = seq_len(size(extra$replicates)), scenario = names(extra$scenarios), stringsAsFactors = FALSE)
  write(in_chunks(jobs, function(s, i) validate_once(s, i, design, config), 20), "validation_post_hoc")
}

if (step == "fit") {
  e1 <- c("rnfl", "age", "iop")
  e2 <- c("cct", "age", "iop")
  # name, cohort, predictors, exams used as baseline
  analyses <- list(
    list("main", "main", e1, 1), list("above_floor", "above_floor", e1, 1),
    list("with_angle_closure", "with_angle_closure", e1, 1), list("few_unseen", "few_unseen", e1, 1),
    list("unseen_as_low", "unseen_as_low", e1, 1), list("two_exam_baseline", "main", e1, 2),
    list("e2_all_open_angle", "open_angle_all", e2, 1), list("e2_main_cohort", "main", e2, 1)
  )
  points <- attempts <- described <- list()
  for (a in analyses) {
    name <- a[[1]]
    data <- read(a[[2]])
    if (a[[4]] == 2) data <- data[data$eye_id %in% data$eye_id[data$visit >= 3], ]
    models <- choose_structures(data, a[[3]], config, a[[4]])
    attempts[[name]] <- cbind(analysis = name, models$attempts)
    points[[name]] <- cbind(analysis = name, point_estimates(models, a[[3]]))
    described[[name]] <- rbind(cbind(analysis = name, model = "all exams", describe_fit(models$star$fit)),
      cbind(analysis = name, model = "later exams", describe_fit(models$later$fit)))
    main <- name == "main"
    draws <- bootstrap_estimands(data, a[[3]], config, models$levels, size(if (main) config$bootstrap$main else config$bootstrap$sensitivity),
      config$bootstrap$seed, unadjusted = main, exams_in_baseline = a[[4]])
    write(cbind(analysis = name, draws), paste0("bootstrap_", name))
    if (main) {
      main_data <- data
      main_levels <- models$levels
      points[[name]]$unadjusted <- all_estimands(data, e1, config, models$levels, TRUE)$unadjusted
      fit <- models$star$fit
      write(cbind(data[c("patient_id", "eye_id", "t", "y")], fitted = stats::fitted(fit), residual = stats::residuals(fit)), "residuals")
      effects <- lme4::ranef(fit)
      write(do.call(rbind, lapply(names(effects), function(g) do.call(rbind, lapply(names(effects[[g]]), function(k)
        data.frame(group = g, term = k, value = effects[[g]][[k]]))))), "random_effects")
    }
  }
  write(bind_rows(points), "estimates")
  write(do.call(rbind, attempts), "attempts")
  write(do.call(rbind, described), "parameters")

  # The same estimands at every step of the plan's order, whichever step is used above.
  write(bind_rows(lapply(config$ladder, function(s) {
    cbind(level = s$level, step = s$name, all_estimands(main_data, e1, config, c(star = s$level, later = s$level))[1, ])
  })), "by_step")
  write(leave_one_out(main_data, e1, config, main_levels), "leave_one_out")

  # Missing RNFL: imputation in all open-angle eyes.
  rule <- config$imputation
  all_eyes <- read("open_angle_all")
  sets <- size(rule$datasets)
  imputed <- over(seq_len(sets), function(m) {
    set.seed(rule$seed + m)
    one <- impute_once(all_eyes, config, rule$iterations)
    point <- all_estimands(one$data, e1, config, main_levels)[1, ]
    draws <- bootstrap_estimands(one$data, e1, config, main_levels, size(rule$resamples_per_dataset), rule$seed + 1000L * m, cores = 1L)
    draws <- draws[draws$predictor == "rnfl", ]
    filled <- one$data[is.na(all_eyes$rnfl) & !duplicated(all_eyes$eye_id), ]
    list(
      points = do.call(rbind, lapply(c("beta_star", "b3", "later"), function(k)
        data.frame(dataset = m, estimand = k, estimate = point[[k]], variance = stats::var(draws[[k]], na.rm = TRUE),
          failed = sum(is.na(draws[[k]]))))),
      trace = cbind(dataset = m, one$trace),
      values = data.frame(dataset = m, rnfl = filled$rnfl)
    )
  })
  write(do.call(rbind, lapply(imputed, `[[`, "points")), "imputation_points")
  write(do.call(rbind, lapply(imputed, `[[`, "trace")), "imputation_trace")
  write(do.call(rbind, lapply(imputed, `[[`, "values")), "imputation_values")
  pooled <- do.call(rbind, lapply(c("beta_star", "b3", "later"), function(k) {
    p <- do.call(rbind, lapply(imputed, `[[`, "points"))
    p <- p[p$estimand == k, ]
    cbind(estimand = k, pool(p$estimate, p$variance))
  }))
  write(pooled, "imputation_pooled")
}
