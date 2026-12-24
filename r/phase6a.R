# Rscript r/phase6a.R <project folder>
# Fits the synthetic reference trials with lme4, to check the batched Python routine.
root <- normalizePath(commandArgs(trailingOnly = TRUE)[1])
folder <- file.path(Sys.getenv("OPHTHASTAT_ARTIFACTS", file.path(root, "artifacts")), "phase6a")
trials <- as.data.frame(arrow::read_parquet(file.path(folder, "reference_trials.parquet")))
fit_one <- function(d) {
  d$patient <- factor(d$patient)
  control <- lme4::lmerControl(
    optimizer = "bobyqa", optCtrl = list(maxfun = 1e5, rhobeg = 0.02, rhoend = 1e-9),
    check.conv.singular = "ignore", calc.derivs = FALSE
  )
  fit <- lme4::lmer(y ~ t * treated + (1 + t | patient), d, REML = TRUE, control = control)
  g <- lme4::VarCorr(fit)$patient
  data.frame(
    dataset = d$dataset[1], scenario = d$scenario[1],
    estimate = lme4::fixef(fit)[["t:treated"]], se = sqrt(as.matrix(stats::vcov(fit))["t:treated", "t:treated"]),
    residual_variance = stats::sigma(fit)^2, g11 = g[1, 1], g12 = g[1, 2], g22 = g[2, 2],
    singular = lme4::isSingular(fit, tol = 1e-4)
  )
}
fits <- do.call(rbind, lapply(split(trials, trials$dataset), fit_one))
arrow::write_parquet(fits, file.path(folder, "reference_fits.parquet"))
packages <- c("lme4", "Matrix", "arrow")
versions <- data.frame(
  item = c("R", packages),
  value = c(R.version.string, vapply(packages, function(p) as.character(utils::packageVersion(p)), ""))
)
arrow::write_parquet(versions, file.path(folder, "reference_versions.parquet"))
