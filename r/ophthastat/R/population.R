# Population step: fixed effects and variances from training patients only.

grouping_term <- function(terms, group) {
  if (is.null(terms) || is.na(terms)) return(NULL)
  bar <- if (grepl("||", terms, fixed = TRUE)) "" else "|"
  paste0("(", terms, bar, " ", group, ")")
}

model_formula <- function(degree, step) {
  fixed <- if (degree == 2) c("t", "I(t^2)") else "t"
  stats::as.formula(paste("y ~", paste(c(
    fixed, grouping_term(step$patient, "patient_id"), grouping_term(step$eye, "eye_id")
  ), collapse = " + ")), env = globalenv())
}

# One call to lme4, with everything it said.
attempt_fit <- function(formula, data, optimiser, config) {
  said <- character()
  started <- proc.time()[["elapsed"]]
  note <- function(w) {
    said <<- c(said, conditionMessage(w))
    invokeRestart(if (inherits(w, "warning")) "muffleWarning" else "muffleMessage")
  }
  fit <- tryCatch(
    withCallingHandlers(
      lme4::lmer(formula, data, REML = config$fitting$reml, control = lme4::lmerControl(
        optimizer = optimiser, check.conv.singular = "ignore"
      )),
      warning = note, message = note
    ),
    error = function(e) {
      said <<- c(said, paste("error:", conditionMessage(e)))
      NULL
    }
  )
  code <- if (is.null(fit)) NA_integer_ else as.integer(fit@optinfo$conv$opt)
  extra <- if (is.null(fit)) NULL else unlist(fit@optinfo$conv$lme4$messages)
  said <- unique(c(said, extra))
  converged <- !is.null(fit) && isTRUE(code == 0L) && length(said) == 0
  singular <- if (is.null(fit)) NA else lme4::isSingular(fit, tol = config$fitting$singular_tolerance)
  list(fit = fit, record = data.frame(
    optimiser = optimiser, converged = converged, singular = singular, code = code,
    messages = paste(said, collapse = " | "), seconds = proc.time()[["elapsed"]] - started
  ))
}

#' Fit one population model, simplifying in the order fixed in the plan
#'
#' Every attempt is returned, including failed ones.
#' @param data Training exams: patient_id, eye_id, t, y.
#' @param model "M2", "M3" or "M7".
#' @param config The contents of config/models.yaml.
fit_population <- function(data, model, config) {
  spec <- config$models[[model]]
  steps <- if (spec$ladder) config$ladder else list(config$eye_intercept_only)
  attempts <- list()
  usable <- NULL
  accepted <- FALSE
  for (step in steps) {
    for (optimiser in config$fitting$optimisers) {
      result <- attempt_fit(model_formula(spec$degree, step), data, optimiser, config)
      attempts[[length(attempts) + 1]] <- cbind(model = model, level = step$level, step = step$name, result$record)
      if (result$record$converged) break
    }
    if (result$record$converged) {
      usable <- list(fit = result$fit, step = step, singular = result$record$singular)
      accepted <- !result$record$singular
    }
    if (accepted) break
  }
  attempts <- do.call(rbind, attempts)
  if (is.null(usable)) return(list(parameters = NULL, attempts = attempts, fit = NULL))
  parameters <- extract_parameters(usable$fit, model, spec$degree)
  parameters$level <- usable$step$level
  parameters$step <- usable$step$name
  parameters$singular <- usable$singular
  parameters$training_patients <- unique(as.character(data$patient_id))
  list(parameters = parameters, attempts = attempts, fit = usable$fit)
}

# lme4 splits "||" terms into several blocks; put them back into 2 x 2 matrices.
extract_parameters <- function(fit, model, degree) {
  blocks <- lme4::VarCorr(fit)
  collect <- function(group) {
    out <- matrix(0, 2, 2, dimnames = rep(list(c("(Intercept)", "t")), 2))
    for (name in names(blocks)[sub("\\.\\d+$", "", names(blocks)) == group]) {
      block <- as.matrix(blocks[[name]])
      out[rownames(block), colnames(block)] <- block
    }
    unname(out)
  }
  list(
    model = model, degree = degree, beta = unname(lme4::fixef(fit)),
    beta_covariance = unname(as.matrix(stats::vcov(fit))),
    patient = collect("patient_id"), eye = collect("eye_id"), sigma = stats::sigma(fit)
  )
}

#' Fixed effects, SDs and correlations as one named vector
parameter_vector <- function(p) {
  correlation <- function(m) if (all(diag(m) > 0)) m[1, 2] / sqrt(m[1, 1] * m[2, 2]) else NA_real_
  c(
    intercept_db = p$beta[1], slope_db_per_year = p$beta[2],
    curvature_db_per_year2 = if (p$degree == 2) p$beta[3] else NA_real_,
    patient_intercept_sd = sqrt(p$patient[1, 1]), patient_slope_sd = sqrt(p$patient[2, 2]),
    patient_correlation = correlation(p$patient),
    eye_intercept_sd = sqrt(p$eye[1, 1]), eye_slope_sd = sqrt(p$eye[2, 2]),
    eye_correlation = correlation(p$eye), residual_sd = p$sigma
  )
}
