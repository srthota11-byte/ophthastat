# Rscript r/phase5.R <name> <project folder>
# Cross-validates the mixed regressions on every data set of artifacts/phase5/inputs/<name>.parquet.
# Column "run" separates the data sets. "ophthastat phase5" prepares the file and scores the result.
arguments <- commandArgs(trailingOnly = TRUE)
name <- arguments[1]
root <- normalizePath(arguments[2])
if (requireNamespace("pkgload", quietly = TRUE)) {
  pkgload::load_all(file.path(root, "r", "ophthastat"), quiet = TRUE)
} else {
  library(ophthastat)
}
config <- yaml::read_yaml(file.path(root, "config", "risk_models.yaml"))
folder <- file.path(Sys.getenv("OPHTHASTAT_ARTIFACTS", file.path(root, "artifacts")), "phase5")
write <- function(data, name) {
  path <- file.path(folder, "r", paste0(name, ".parquet"))
  dir.create(dirname(path), recursive = TRUE, showWarnings = FALSE)
  arrow::write_parquet(data, path)
}
packages <- c("lme4", "Matrix", "minqa", "nloptr", "arrow", "yaml")
write(data.frame(item = c("R", "platform", "BLAS", packages), value = c(R.version.string, R.version$platform,
  basename(sessionInfo()$BLAS), vapply(packages, function(p) as.character(utils::packageVersion(p)), ""))), "versions")

data <- as.data.frame(arrow::read_parquet(file.path(folder, "inputs", paste0(name, ".parquet"))))
real <- !startsWith(name, "synthetic")
if (real) assert_development(root, data)
runs <- split(seq_len(nrow(data)), data$run)
chunks <- split(names(runs), ceiling(seq_along(runs) / 10))
models <- lapply(config$models, unlist)
if (!real) models <- models["H3"] # the synthetic data sets test the confirmatory model
parts <- over(chunks, function(chunk) {
  one <- lapply(chunk, function(r) {
    d <- data[runs[[r]], ]
    if (!is.null(d$precision) && anyNA(d$precision)) d$precision <- NULL
    lapply(cross_validate_risk(d, models, config), function(x) if (is.null(x)) NULL else cbind(run = r, x))
  })
  lapply(stats::setNames(nm = names(one[[1]])), function(k) bind_rows(Filter(Negate(is.null), lapply(one, `[[`, k))))
})
for (k in names(parts[[1]])) write(bind_rows(lapply(parts, `[[`, k)), paste0(name, "_", k))
