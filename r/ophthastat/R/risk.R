# H3: mixed regression of an eye's later slope on baseline predictors, with a random patient intercept.
# A new patient has no known patient effect, so predictions use the fixed effects only.

risk_attempt <- function(data, predictors, optimiser, config) {
  said <- character()
  note <- function(w) {
    said <<- c(said, conditionMessage(w))
    invokeRestart(if (inherits(w, "warning")) "muffleWarning" else "muffleMessage")
  }
  formula <- stats::as.formula(paste("y ~", paste(c(predictors, "(1 | patient_id)"), collapse = " + ")), env = globalenv())
  arguments <- list(formula, data = data, REML = config$fitting$reml, control = lme4::lmerControl(
    optimizer = optimiser, check.conv.singular = "ignore"
  ))
  if (!is.null(data$precision)) arguments$weights <- data$precision
  fit <- tryCatch(withCallingHandlers(do.call(lme4::lmer, arguments), warning = note, message = note),
    error = function(e) {
      said <<- c(said, paste("error:", conditionMessage(e)))
      NULL
    }
  )
  code <- if (is.null(fit)) NA_integer_ else as.integer(fit@optinfo$conv$opt)
  if (!is.null(fit)) said <- c(said, unlist(fit@optinfo$conv$lme4$messages))
  said <- unique(said)
  list(fit = fit, record = data.frame(
    optimiser = optimiser, converged = !is.null(fit) && isTRUE(code == 0L) && length(said) == 0,
    singular = if (is.null(fit)) NA else lme4::isSingular(fit, tol = config$fitting$singular_tolerance),
    messages = paste(said, collapse = " | ")
  ))
}

#' Fit the regression of later slope on baseline predictors
#'
#' The second optimiser is used only if the first does not converge. The patient term is never removed.
#' @param data One row per eye: patient_id, y and the predictors. A column "precision" weights the residuals.
#' @param predictors Column names.
#' @param config The contents of config/risk_models.yaml.
fit_risk <- function(data, predictors, config) {
  if (anyNA(data[c("y", predictors)])) stop("a training eye has a missing outcome or predictor", call. = FALSE)
  if (!anyDuplicated(data$patient_id)) return(fit_risk_single(data, predictors))
  records <- list()
  for (optimiser in config$fitting$optimisers) {
    one <- risk_attempt(data, predictors, optimiser, config)
    records[[length(records) + 1]] <- one$record
    if (one$record$converged) break
  }
  records <- do.call(rbind, records)
  if (!one$record$converged) return(list(parameters = NULL, attempts = records))
  variances <- as.data.frame(lme4::VarCorr(one$fit))
  list(parameters = list(
    predictors = predictors, beta = lme4::fixef(one$fit), covariance = as.matrix(stats::vcov(one$fit)),
    patient_variance = variances$vcov[variances$grp == "patient_id"], residual_variance = stats::sigma(one$fit)^2,
    singular = one$record$singular, training_patients = unique(as.character(data$patient_id)), training_eyes = nrow(data)
  ), attempts = records)
}

# One eye per patient: the patient and residual variances cannot be told apart, so their sum is estimated.
fit_risk_single <- function(data, predictors) {
  if (!is.null(data$precision)) stop("weights need patients with two eyes", call. = FALSE)
  fit <- stats::lm(stats::reformulate(predictors, "y"), data)
  list(parameters = list(
    predictors = predictors, beta = stats::coef(fit), covariance = stats::vcov(fit), patient_variance = 0,
    residual_variance = stats::sigma(fit)^2, singular = NA, training_patients = as.character(data$patient_id),
    training_eyes = nrow(data)
  ), attempts = data.frame(optimiser = "least squares", converged = TRUE, singular = NA, messages = ""))
}

#' Predictive mean and SD of the later slope of eyes of new patients
#' @param parameters From fit_risk().
#' @param new One row per eye with the predictors. An outcome column must be blank or absent.
predict_risk <- function(parameters, new) {
  if (any(as.character(new$patient_id) %in% parameters$training_patients)) {
    stop("a patient is in both training and prediction", call. = FALSE)
  }
  if (!is.null(new$y) && !all(is.na(new$y))) stop("outcomes of the eyes to predict must be blank", call. = FALSE)
  x <- cbind(1, as.matrix(new[parameters$predictors]))
  if (anyNA(x)) stop("an eye to predict has a missing predictor", call. = FALSE)
  from_beta <- rowSums((x %*% parameters$covariance) * x)
  data.frame(
    patient_id = new$patient_id, eye_id = new$eye_id, mean = drop(x %*% parameters$beta),
    sd = sqrt(from_beta + parameters$patient_variance + parameters$residual_variance)
  )
}

risk_row <- function(p) {
  se <- sqrt(diag(p$covariance))
  names(se) <- paste0("se_", c("intercept", p$predictors))
  beta <- p$beta
  names(beta) <- paste0("b_", c("intercept", p$predictors))
  data.frame(singular = p$singular, patients = length(p$training_patients), eyes = p$training_eyes,
    patient_sd = sqrt(p$patient_variance), residual_sd = sqrt(p$residual_variance), t(beta), t(se))
}

#' Patient-grouped cross-validation, then one fit to every training patient
#'
#' Held-out outcomes are blanked before anything is fitted.
#' @param data One data set: patient_id, eye_id, fold, y, the predictors and set ("train" or "new").
#'   Eyes with set "new" are predicted by the full fit and never used for training.
#' @param models Named list of predictor names.
#' @param config The contents of config/risk_models.yaml.
cross_validate_risk <- function(data, models, config) {
  if (any(tapply(data$fold, as.character(data$patient_id), function(f) length(unique(f))) != 1)) {
    stop("a patient is in more than one fold", call. = FALSE)
  }
  predictions <- fits <- attempts <- list()
  train <- data[data$set == "train", ]
  for (fold in c(sort(unique(train$fold)), 0)) { # 0: the full fit
    held <- if (fold == 0) data[data$set == "new", ] else train[train$fold == fold, ]
    used <- if (fold == 0) train else train[train$fold != fold, ]
    held$y <- rep(NA_real_, nrow(held))
    for (m in names(models)) {
      one <- fit_risk(used, models[[m]], config)
      attempts[[length(attempts) + 1]] <- cbind(model = m, fold = fold, one$attempts)
      if (is.null(one$parameters)) next
      fits[[length(fits) + 1]] <- cbind(model = m, fold = fold, risk_row(one$parameters))
      if (nrow(held)) predictions[[length(predictions) + 1]] <- cbind(model = m, fold = fold, predict_risk(one$parameters, held))
    }
  }
  list(predictions = do.call(rbind, predictions), fits = bind_rows(fits), attempts = do.call(rbind, attempts))
}
