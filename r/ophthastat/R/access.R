# UWHVF is the only dataset with a hold-out. This function has no argument that
# could name the protected folder; opening it is possible only from Python,
# through the gate described in docs/LEAKAGE_PREVENTION.md.

tables <- c(
  "visits", "points", "rate_eyes", "rate_exams", "forecast_landmarks",
  "forecast_history", "forecast_targets", "risk_landmarks", "risk_predictors", "risk_outcomes"
)

#' Read one UWHVF table for development patients
#' @param root Project folder.
#' @param table Table name, for example "rate_exams".
load_development <- function(root, table) {
  if (length(table) != 1 || !table %in% tables) {
    stop("unknown table: ", paste(table, collapse = ", "), call. = FALSE)
  }
  path <- file.path(root, "data", "processed", "uwhvf", "development", paste0(table, ".parquet"))
  data <- as.data.frame(arrow::read_parquet(path))
  assert_development(root, data)
  data
}

#' Stop if a table holds anyone who is not a development patient
#' @param root Project folder.
#' @param data A data frame with an eye_id column. A patient_id column must agree with it.
assert_development <- function(root, data) {
  split <- as.data.frame(arrow::read_parquet(file.path(root, "data", "private", "uwhvf_split.parquet")))
  patient <- sub(":[RL]$", "", data$eye_id)
  side <- split$partition[match(patient, split$patient_id)]
  if (anyNA(side)) stop("patients without an assignment", call. = FALSE)
  if (any(side != "development")) stop("protected patients found in a development table", call. = FALSE)
  if (!is.null(data$patient_id) && any(as.character(data$patient_id) != patient)) {
    stop("patient and eye numbers disagree", call. = FALSE)
  }
  invisible(data)
}

#' Read the study rules shared with Python
#' @param root Project folder.
study_config <- function(root) yaml::read_yaml(file.path(root, "config", "study.yaml"))
