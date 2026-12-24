# Shared by integrated.qmd, brief.qmd and portfolio.qmd. Numbers come from results/report/claims.csv.
library(knitr)
options(knitr.kable.NA = "")
results <- file.path("..", "results")
read <- function(name) read.csv(file.path(results, paste0(name, ".csv")), check.names = FALSE, na.strings = "", encoding = "UTF-8", colClasses = "character")
claims <- read("report/claims")
v <- function(id) {
  found <- claims$value[claims$id == id]
  if (length(found) != 1) stop("unknown claim: ", id)
  found
}
show <- function(d, ...) asis_output(paste0("\n\n", paste(kable(d, row.names = FALSE, format = "pipe", ...), collapse = "\n"), "\n\n"))
manifest <- jsonlite::read_json(file.path(results, "report", "manifest.json"))
short <- function(commit) substr(commit, 1, 7)
if (identical(pandoc_to(), "typst")) {
  dir.create("_figures", showWarnings = FALSE)
  invisible(file.copy(list.files(file.path(results, "report", "figures"), full.names = TRUE), "_figures", overwrite = TRUE))
}
