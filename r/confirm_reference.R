# Rscript r/confirm_reference.R <folder>
# Recomputes a rehearsal result from the stored predictions and made-up outcomes. Written apart from
# the evaluation and shares no code with it. Uses only base R and arrow.
folder <- commandArgs(trailingOnly = TRUE)[1]
read <- function(name) as.data.frame(arrow::read_parquet(file.path(folder, paste0(name, ".parquet"))))
exists_ <- function(name) file.exists(file.path(folder, paste0(name, ".parquet")))
set.seed(1)

compare <- function(hypothesis, comparator, patient, difference, denominator = NULL) {
  d <- tapply(difference, patient, mean)
  n <- length(d)
  p <- if (mean(d) > 0) stats::t.test(d)$p.value else 1
  flips <- replicate(4000, abs(mean(d * sample(c(-1, 1), n, TRUE))) >= abs(mean(d)))
  picks <- matrix(sample.int(n, 4000 * n, TRUE), n)
  resampled <- colMeans(matrix(d[picks], n))
  ends <- stats::quantile(resampled, c(0.025, 0.975), names = FALSE)
  out <- data.frame(hypothesis = hypothesis, comparator = comparator, patients = n, gain = mean(d), low = ends[1], high = ends[2], p = p,
    p_sign_flip = if (mean(d) > 0) mean(flips) else 1, r2 = NA)
  if (!is.null(denominator)) out$r2 <- mean(d) / mean(tapply(denominator, patient, mean))
  out
}

rows <- list()
target <- read("forecast_targets")
if (exists_("point_forecasts")) {
  f <- read("point_forecasts")
  loss <- function(m) {
    one <- f[f$model == m, ]
    abs(one$mean[match(target$eye_id, one$eye_id)] - target$target_mtd_db)
  }
  if ("M3" %in% f$model) for (m in c("M0", "M1")) rows[[m]] <- compare("H1", m, target$patient_id, loss(m) - loss("M3"))
}

# CRPS of a mixture of normals from the exact pairwise formula. The evaluation integrates numerically.
spread <- function(gap, sd) 2 * sd * stats::dnorm(gap / sd) + gap * (2 * stats::pnorm(gap / sd) - 1)
crps <- function(mean, sd, y) {
  pairs <- 0
  for (k in seq_along(mean)) pairs <- pairs + sum(spread(mean[k] - mean, sqrt(sd[k]^2 + sd^2)))
  base::mean(spread(y - mean, sd)) - pairs / (2 * length(mean)^2)
}
if (exists_("distributions")) {
  f <- read("distributions")
  cores <- if (.Platform$OS.type == "windows") 1L else parallel::detectCores()
  score <- function(m) {
    parts <- split(f[f$model == m, ], factor(f$eye_id[f$model == m], target$eye_id))
    unlist(parallel::mclapply(seq_along(parts), function(i) crps(parts[[i]]$mean, parts[[i]]$sd, target$target_mtd_db[i]), mc.cores = cores))
  }
  rows$h2 <- compare("H2", "M3", target$patient_id, score("M3") - score("M4"))
}

if (exists_("slopes")) {
  f <- read("slopes")
  exams <- read("risk_outcomes")
  observed <- vapply(split(exams, exams$eye_id), function(e) unname(stats::coef(stats::lm(mtd_db ~ t, e))[2]), 1)[f$eye_id]
  constant <- read("comparator")$mean_slope_db_per_year
  rows$h3 <- compare("H3", "development mean slope", f$patient_id, (constant - observed)^2 - (f$mean - observed)^2, (constant - observed)^2)
}

raw <- vapply(c("H1", "H2", "H3"), function(h) {
  p <- unlist(lapply(rows, function(r) if (r$hypothesis == h) r$p))
  if (is.null(p)) 1 else max(p)
}, 1)
family <- data.frame(hypothesis = names(raw), p = raw, p_holm = stats::p.adjust(raw, "holm"))
if (length(rows)) arrow::write_parquet(do.call(rbind, rows), file.path(folder, "reference_comparisons.parquet"))
arrow::write_parquet(family, file.path(folder, "reference_family.parquet"))
