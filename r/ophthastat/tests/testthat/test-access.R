# All values here are made up.
fake_project <- function(patients) {
  root <- withr::local_tempdir(.local_envir = parent.frame())
  dir.create(file.path(root, "data", "private"), recursive = TRUE)
  dir.create(file.path(root, "data", "processed", "uwhvf", "development"), recursive = TRUE)
  arrow::write_parquet(
    data.frame(patient_id = c("uwhvf:1", "uwhvf:2"), partition = c("development", "protected")),
    file.path(root, "data", "private", "uwhvf_split.parquet")
  )
  arrow::write_parquet(
    data.frame(eye_id = paste0(patients, ":R"), mtd_db = -4),
    file.path(root, "data", "processed", "uwhvf", "development", "rate_exams.parquet")
  )
  root
}

test_that("development rows load", {
  expect_equal(load_development(fake_project("uwhvf:1"), "rate_exams")$mtd_db, -4)
})

test_that("a protected or unassigned patient stops the load", {
  expect_error(load_development(fake_project(c("uwhvf:1", "uwhvf:2")), "rate_exams"), "protected patients")
  expect_error(load_development(fake_project("uwhvf:3"), "rate_exams"), "without an assignment")
})

test_that("only declared tables can be named", {
  root <- fake_project("uwhvf:1")
  expect_error(load_development(root, "../../../protected/uwhvf/visits"), "unknown table")
})

test_that("R and Python read the same rows of the real data", {
  root <- normalizePath(file.path(testthat::test_path(), "..", "..", "..", ".."))
  skip_if_not(file.exists(file.path(root, "data", "private", "uwhvf_split.parquet")), "real data not built here")
  published <- read.csv(file.path(root, "results", "partition_counts.csv"))
  published <- published[published$cohort == "rate" & published$partition == "development", ]
  exams <- load_development(root, "rate_exams")
  expect_equal(nrow(exams), published$exams)
  expect_equal(length(unique(exams$eye_id)), published$eyes)
  expect_equal(study_config(root)$sap_version, "1.0")
})
