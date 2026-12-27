# Shared by the final_*.qmd files. Numbers come from results/final/claims.csv.
library(knitr)
options(knitr.kable.NA = "")
results <- file.path("..", "results")
read <- function(name) read.csv(file.path(results, paste0(name, ".csv")), check.names = FALSE, na.strings = "", encoding = "UTF-8", colClasses = "character")
claims <- read("final/claims")
v <- function(id) {
  found <- claims$value[claims$id == id]
  if (length(found) != 1) stop("unknown claim: ", id)
  found
}
show <- function(d, ...) asis_output(paste0("\n\n", paste(kable(d, row.names = FALSE, format = "pipe", ...), collapse = "\n"), "\n\n"))
num <- function(x, k = 2) gsub("-", "\u2212", formatC(as.numeric(x), format = "f", digits = k, big.mark = ","))
if (identical(pandoc_to(), "typst")) {
  dir.create("_figures_final", showWarnings = FALSE)
  invisible(file.copy(list.files(file.path(results, "final", "figures"), full.names = TRUE), "_figures_final", overwrite = TRUE))
}
