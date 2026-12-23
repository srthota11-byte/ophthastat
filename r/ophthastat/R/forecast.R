# Conditioning step: docs/PHASE_2_SPECIFICATION.md, section 2.

fixed_design <- function(t, degree) if (degree == 2) cbind(1, t, t^2) else cbind(1, t)

#' Forecast one exam of one new eye from permitted exams
#' @param p Parameters from fit_population().
#' @param history Data frame with t, y and same_eye (FALSE for the other eye).
#' @param target_t Time of the exam to predict. Its value is not an argument.
#' @return mean, sd (parameters treated as known), sd_with_beta, slope_mean, slope_sd.
condition_and_forecast <- function(p, history, target_t) {
  x_new <- fixed_design(target_t, p$degree)
  z_new <- cbind(1, target_t)
  both <- p$patient + p$eye
  prior <- drop(z_new %*% both %*% t(z_new))
  slope_row <- cbind(0, 1)
  if (nrow(history) == 0) {
    return(c(
      mean = drop(x_new %*% p$beta), sd = sqrt(prior + p$sigma^2),
      sd_with_beta = sqrt(prior + p$sigma^2 + drop(x_new %*% p$beta_covariance %*% t(x_new))),
      slope_mean = p$beta[2], slope_sd = sqrt(both[2, 2])
    ))
  }
  x <- fixed_design(history$t, p$degree)
  z <- cbind(1, history$t)
  same_pair <- outer(history$same_eye, history$same_eye, "==")
  k_history <- z %*% p$patient %*% t(z) + same_pair * (z %*% p$eye %*% t(z)) + diag(p$sigma^2, nrow(z))
  covariance_with <- function(row) {
    row %*% p$patient %*% t(z) + (row %*% p$eye %*% t(z)) * rep(history$same_eye, each = nrow(row))
  }
  k_new <- covariance_with(z_new)
  k_slope <- covariance_with(slope_row)
  root <- chol(k_history)
  solve_k <- function(b) backsolve(root, forwardsolve(t(root), b))
  weights <- solve_k(cbind(t(k_new), t(k_slope)))
  residual <- history$y - drop(x %*% p$beta)
  variance <- prior + p$sigma^2 - sum(k_new * weights[, 1])
  a <- x_new - weights[, 1] %*% x
  c(
    mean = drop(x_new %*% p$beta) + sum(weights[, 1] * residual), sd = sqrt(variance),
    sd_with_beta = sqrt(variance + drop(a %*% p$beta_covariance %*% t(a))),
    slope_mean = p$beta[2] + sum(weights[, 2] * residual),
    slope_sd = sqrt(max(0, both[2, 2] - sum(k_slope * weights[, 2])))
  )
}

check_new_patients <- function(p, landmarks, history) {
  if (length(p$training_patients) == 0) stop("parameters do not say who they came from", call. = FALSE)
  shared <- intersect(p$training_patients, as.character(landmarks$patient_id))
  if (length(shared)) stop(length(shared), " patients are in both training and prediction", call. = FALSE)
  extra <- grep("target.*(mtd|db|y)|observed|outcome", c(names(landmarks), names(history)), value = TRUE)
  if (length(extra)) stop("target values in the prediction input: ", paste(extra, collapse = ", "), call. = FALSE)
  limit <- landmarks$landmark_t[match(history$eye_id, landmarks$eye_id)]
  late <- history$same_eye & history$t > limit + 1e-9
  if (anyNA(limit) || any(late)) stop("history rows postdate their landmark", call. = FALSE)
  age <- landmarks$landmark_age[match(history$eye_id, landmarks$eye_id)]
  if (any(!history$same_eye & history$age_years > age + 1e-9)) {
    stop("other-eye rows postdate the landmark", call. = FALSE)
  }
}

#' Forecast every eye of patients who were not used for training
#' @param use "own_eye" (main), "both_eyes" (secondary) or "population" (diagnostic).
forecast_mixed <- function(p, landmarks, history, use = c("own_eye", "both_eyes", "population")) {
  use <- match.arg(use)
  check_new_patients(p, landmarks, history)
  history <- switch(use, own_eye = history[history$same_eye, ], both_eyes = history, population = history[0, ])
  groups <- split(history[c("t", "y", "same_eye")], factor(history$eye_id, landmarks$eye_id))
  out <- mapply(condition_and_forecast, history = groups, target_t = landmarks$target_t, MoreArgs = list(p = p))
  data.frame(eye_id = landmarks$eye_id, patient_id = landmarks$patient_id, t(out), df = Inf, row.names = NULL)
}

own_eye_summary <- function(history) {
  history <- history[history$same_eye, ]
  do.call(rbind, lapply(split(history, history$eye_id), function(h) {
    n <- nrow(h)
    centre <- mean(h$t)
    sxx <- sum((h$t - centre)^2)
    slope <- sum((h$t - centre) * h$y) / sxx
    data.frame(
      eye_id = h$eye_id[1], n = n, mean_y = mean(h$y), mean_t = centre, sxx = sxx, slope = slope,
      sse_mean = sum((h$y - mean(h$y))^2),
      sse_line = sum((h$y - mean(h$y) - slope * (h$t - centre))^2)
    )
  }))
}

#' M0 (mean of the history) and M1 (least-squares line)
#' @param training_history Histories of training patients, for the pooled residual variance.
#' @return Point forecasts with a pooled normal scale (sd) and the eye's own t scale (sd_own, df_own).
forecast_simple <- function(landmarks, history, training_history, training_patients) {
  check_new_patients(list(training_patients = training_patients), landmarks, history)
  pool <- own_eye_summary(training_history)
  s <- own_eye_summary(history)
  s <- s[match(landmarks$eye_id, s$eye_id), ]
  ahead <- landmarks$target_t - s$mean_t
  build <- function(model, mean, spread, sse, lost) {
    pooled <- sum(pool[[sse]]) / sum(pool$n - lost)
    df <- s$n - lost
    data.frame(
      model = model, eye_id = landmarks$eye_id, patient_id = landmarks$patient_id, mean = mean,
      sd = sqrt(pooled * spread), df = Inf, sd_own = sqrt(s[[sse]] / df * spread), df_own = df,
      slope_mean = if (model == "M1") s$slope else 0,
      slope_sd = if (model == "M1") sqrt(pooled / s$sxx) else NA_real_
    )
  }
  rbind(
    build("M0", s$mean_y, 1 + 1 / s$n, "sse_mean", 1),
    build("M1", s$mean_y + s$slope * ahead, 1 + 1 / s$n + ahead^2 / s$sxx, "sse_line", 2)
  )
}
