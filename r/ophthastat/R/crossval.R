# Patient-grouped cross-validation. Input files never contain a target value.

bind_rows <- function(frames) {
  columns <- unique(unlist(lapply(frames, names)))
  do.call(rbind, lapply(frames, function(f) {
    for (missing in setdiff(columns, names(f))) f[[missing]] <- NA
    f[columns]
  }))
}

#' Fit on nine folds and forecast the tenth
#' @param exams Training exams of every development patient.
#' @param tasks,histories Forecast tasks and permitted histories, all tasks together.
#' @param folds patient_id and fold for one repeat.
cross_validate_fold <- function(exams, tasks, histories, folds, held_out, config, models, full = TRUE) {
  held <- folds$patient_id[folds$fold == held_out]
  training <- exams[exams$patient_id %in% setdiff(folds$patient_id, held), ]
  if (length(intersect(training$patient_id, held))) stop("validation patients in training", call. = FALSE)
  predictions <- attempts <- parameters <- list()
  add <- function(p, model, use, task) {
    predictions[[length(predictions) + 1]] <<- cbind(p[setdiff(names(p), "model")], model = model, use = use, task = task)
  }
  fits <- lapply(stats::setNames(models, models), function(m) fit_population(training, m, config))
  for (m in models) {
    attempts[[m]] <- cbind(fold = held_out, fits[[m]]$attempts)
    if (!is.null(fits[[m]]$parameters)) {
      p <- fits[[m]]$parameters
      parameters[[m]] <- data.frame(
        fold = held_out, model = m, level = p$level, step = p$step, singular = p$singular,
        training_patients = length(p$training_patients), training_exams = nrow(training), t(parameter_vector(p))
      )
    }
  }
  for (task in unique(tasks$task)) {
    in_task <- tasks[tasks$task == task, ]
    landmarks <- in_task[in_task$patient_id %in% held, ]
    if (nrow(landmarks) == 0) next
    all_history <- histories[histories$task == task, ]
    history <- all_history[all_history$eye_id %in% landmarks$eye_id, ]
    pool <- all_history[all_history$same_eye & all_history$patient_id %in% training$patient_id, ]
    simple <- forecast_simple(landmarks, history, pool, unique(training$patient_id))
    for (m in c("M0", "M1")) add(simple[simple$model == m, ], m, "own_eye", task)
    for (m in models) {
      p <- fits[[m]]$parameters
      if (is.null(p)) next
      add(forecast_mixed(p, landmarks, history), m, "own_eye", task)
      if (m == "M3" && full) {
        for (use in c("both_eyes", "population")) add(forecast_mixed(p, landmarks, history, use), m, use, task)
      }
    }
  }
  list(
    predictions = cbind(fold = held_out, bind_rows(predictions)),
    attempts = do.call(rbind, attempts), parameters = do.call(rbind, parameters)
  )
}

#' Run something for each element, on several cores where the system allows it
over <- function(x, f, ..., cores = parallel::detectCores()) {
  if (.Platform$OS.type == "windows") cores <- 1L
  out <- parallel::mclapply(x, f, ..., mc.cores = cores, mc.preschedule = FALSE)
  broken <- vapply(out, inherits, logical(1), "try-error")
  if (any(broken)) stop("a worker failed: ", out[[which(broken)[1]]], call. = FALSE)
  out
}
