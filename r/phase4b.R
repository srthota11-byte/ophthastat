# Independent reference for the joint model of Phase 4B: the same model fitted with nlme.
# Usage: Rscript r/phase4b.R <input.csv> <output.csv>. Synthetic data only.
suppressPackageStartupMessages(library(nlme))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1])
unit <- 4 # um; keeps both outcomes on a similar scale
long <- rbind(
  data.frame(d[c("person", "eye", "visit", "t")], m = "field", y = d$field),
  data.frame(d[c("person", "eye", "visit", "t")], m = "scan", y = d$scan / unit)
)
long$f <- as.numeric(long$m == "field")
long$s <- 1 - long$f
long$ft <- long$f * long$t
long$st <- long$s * long$t
long$m <- factor(long$m)
long <- long[order(long$person, long$eye, long$visit, long$m), ]
control <- lmeControl(maxIter = 200, msMaxIter = 500, opt = "optim")

rows <- list()
add <- function(model, fit, terms, scale) {
  v <- lapply(fit$modelStruct$reStruct, function(x) as.matrix(x) * fit$sigma^2)
  total <- (v$person + v$eye) * outer(scale, scale)
  beta <- fixef(fit) * scale
  rate <- terms == "ft"
  out <- data.frame(model = model, quantity = c("field_rate_mean", "field_rate_sd", "field_level_sd"),
                    value = c(beta[rate], sqrt(total[rate, rate]), sqrt(total[1, 1])))
  rows[[length(rows) + 1]] <<- out
  total
}
b <- lme(y ~ 0 + f + ft, long[long$m == "field", ], method = "REML", control = control,
         random = list(person = pdSymm(~ 0 + f + ft), eye = pdSymm(~ 0 + f + ft)))
add("B", b, c("f", "ft"), c(1, 1))
rows[[length(rows) + 1]] <- data.frame(model = "B", quantity = "field_noise_sd", value = b$sigma)

joint <- lme(y ~ 0 + f + ft + s + st, long, method = "REML", control = control,
             random = list(person = pdSymm(~ 0 + f + ft + s + st), eye = pdSymm(~ 0 + f + ft + s + st)),
             weights = varIdent(form = ~ 1 | m),
             correlation = corCompSymm(0.01, form = ~ 1 | person / eye / visit))
total <- add("C", joint, c("f", "ft", "s", "st"), c(1, 1, unit, unit))
r <- cov2cor(total)
ratio <- coef(joint$modelStruct$varStruct, unconstrained = FALSE, allCoef = TRUE)
rows[[length(rows) + 1]] <- data.frame(
  model = "C",
  quantity = c("scan_rate_mean", "scan_rate_sd", "scan_level_sd", "rate_link", "level_link",
               "field_noise_sd", "scan_noise_sd", "noise_link"),
  value = c(fixef(joint)[["st"]] * unit, sqrt(total[4, 4]), sqrt(total[3, 3]), r[2, 4], r[1, 3],
            joint$sigma * ratio[["field"]], joint$sigma * ratio[["scan"]] * unit,
            coef(joint$modelStruct$corStruct, unconstrained = FALSE)))
write.csv(do.call(rbind, rows), args[2], row.names = FALSE)
