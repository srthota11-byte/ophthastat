# New patients under the Bayesian models (plan, section 7).
#
# Population parameters come from posterior draws of training patients. For every draw, the line of
# a new eye is conditioned on its permitted history. A forecast is a mixture of normal
# distributions, one per draw, so it carries the uncertainty about the population, about the eye
# and about the noise of the target exam.

parameter_names <- c(
  level = "level", rate = "rate", tau_patient1 = "tau_patient[1]", tau_patient2 = "tau_patient[2]", tau_eye1 = "tau_eye[1]",
  tau_eye2 = "tau_eye[2]", rho_patient = "rho_patient", rho_eye = "rho_eye", sigma = "sigma", lambda = "lambda[1]",
  delta = "delta[1]", kappa1 = "kappa[1]", kappa2 = "kappa[2]", nu = "nu[1]", tau_visit = "tau_visit[1]"
)

#' Posterior draws as a plain table, evenly thinned
#' @param result From sample_posterior().
population_draws <- function(result, size = Inf) {
  m <- as.data.frame(posterior::as_draws_matrix(result$draws))
  names(m) <- sub("^(level|rate)\\[1\\]$", "\\1", names(m))
  keep <- parameter_names[parameter_names %in% names(m)]
  out <- stats::setNames(m[unname(keep)], names(keep))
  if (is.null(out$lambda)) out$lambda <- 0
  if (size < nrow(out)) out <- out[round(seq(1, nrow(out), length.out = size)), ]
  row.names(out) <- NULL
  out
}

# Symmetric 2 x 2 matrices held as lists of vectors, one element per draw.
sym <- function(a, b, c) list(a = a, b = b, c = c)
sym_inverse <- function(m) {
  det <- m$a * m$c - m$b^2
  sym(m$c / det, -m$b / det, m$a / det)
}
sym_times <- function(m, x) list(m$a * x[[1]] + m$b * x[[2]], m$b * x[[1]] + m$c * x[[2]])
dot <- function(x, y) x[[1]] * y[[1]] + x[[2]] * y[[2]]
# M - U K U for symmetric matrices
sym_reduce <- function(m, u, k) {
  first <- sym_times(k, list(u$a, u$b))
  second <- sym_times(k, list(u$b, u$c))
  sym(m$a - dot(list(u$a, u$b), first), m$b - dot(list(u$a, u$b), second), m$c - dot(list(u$b, u$c), second))
}

# w has density proportional to exp(-w - c w - a w^2 / 2) on w > 0.
draw_w <- function(a, c) {
  z <- -(1 + c) / sqrt(a)
  u <- stats::runif(length(a))
  x <- stats::qnorm(log(u) + stats::pnorm(z, log.p = TRUE), lower.tail = FALSE, log.p = TRUE)
  w <- (z + x) / sqrt(a)
  flat <- !(a > 1e-8 * (1 + c)^2)          # almost no information: an exponential distribution
  w[flat] <- -log(u[flat]) / (1 + c[flat])
  pmax(w, 0)
}

#' Condition one eye's line on its history, for every population draw
#' @param p Draws from population_draws().
#' @param own,other One row of eye_lines() from permitted exams; other may be NULL.
#' @param noise Noise variance for each draw.
#' @return Mean and covariance of the line for each draw, with w drawn once per draw.
condition_line <- function(p, own, other = NULL, noise = p$sigma^2) {
  u <- sym(p$tau_patient1^2, p$rho_patient * p$tau_patient1 * p$tau_patient2, p$tau_patient2^2)
  v <- sym(p$tau_eye1^2, p$rho_eye * p$tau_eye1 * p$tau_eye2, p$tau_eye2^2)
  total <- mapply(`+`, u, v, SIMPLIFY = FALSE)
  zero <- numeric(nrow(p))
  with_noise <- function(m, line) sym(m$a + noise * line$c11, m$b + noise * line$c12, m$c + noise * line$c22)
  # Given w, the population line is (level, rate + lambda) - w (0, lambda).
  centre <- list(p$level, p$rate + p$lambda)
  drift <- list(zero, -p$lambda)
  a <- c <- zero
  if (!is.null(other)) {
    k <- sym_inverse(with_noise(total, other))
    r <- list(other$a_hat - centre[[1]], other$s_hat - centre[[2]])
    d <- list(-drift[[1]], -drift[[2]])
    a <- dot(d, sym_times(k, d))
    c <- dot(d, sym_times(k, r))
    centre <- mapply(`+`, centre, sym_times(u, sym_times(k, r)), SIMPLIFY = FALSE)
    drift <- mapply(`+`, drift, sym_times(u, sym_times(k, d)), SIMPLIFY = FALSE)
    total <- sym_reduce(total, u, k)
  }
  if (!is.null(own)) {
    k <- sym_inverse(with_noise(total, own))
    r <- list(own$a_hat - centre[[1]], own$s_hat - centre[[2]])
    d <- list(-drift[[1]], -drift[[2]])
    a <- a + dot(d, sym_times(k, d))
    c <- c + dot(d, sym_times(k, r))
  }
  skewed <- p$lambda > 0
  w <- zero
  if (any(skewed)) w[skewed] <- draw_w(a[skewed], c[skewed])
  mean <- list(centre[[1]] + w * drift[[1]], centre[[2]] + w * drift[[2]])
  if (!is.null(own)) {
    gap <- list(own$a_hat - mean[[1]], own$s_hat - mean[[2]])
    mean <- mapply(`+`, mean, sym_times(total, sym_times(k, gap)), SIMPLIFY = FALSE)
    total <- sym_reduce(total, total, k)
  }
  list(level = mean[[1]], slope = mean[[2]], covariance = total)
}

noise_sd <- function(p, level) {
  if (is.null(p$kappa1)) return(rep_len(p$sigma, length(level)))
  s <- (-level - 7) / 10
  p$sigma * exp(p$kappa1 * s + p$kappa2 * s^2)
}

# M5 and the extensions have no closed form. Lines are proposed from the Gaussian approximation and
# one of them is kept per draw with probability proportional to its importance weight.
condition_flexible <- function(p, exams, own, proposals = 50, inflate = 1.3) {
  s <- nrow(p)
  typical <- noise_sd(p, rep(mean(exams$y), s))^2
  if (!is.null(p$nu)) typical <- typical * p$nu / (p$nu - 2)
  if (!is.null(p$tau_visit)) typical <- typical + p$tau_visit^2
  big <- p[rep(seq_len(s), proposals), ]
  v <- rep(typical, proposals) * inflate
  line <- condition_line(big, own, noise = v)
  l11 <- sqrt(line$covariance$a)
  l21 <- line$covariance$b / l11
  l22 <- sqrt(pmax(line$covariance$c - l21^2, 0))
  z <- stats::rnorm(length(v))
  level <- line$level + l11 * z
  slope <- line$slope + l21 * z + l22 * stats::rnorm(length(v))
  # What the proposal used in place of the likelihood
  k <- sym_inverse(sym(v * own$c11, v * own$c12, v * own$c22))
  gap <- list(own$a_hat - level, own$s_hat - slope)
  weight <- 0.5 * dot(gap, sym_times(k, gap)) + log(v)
  for (i in seq_len(nrow(exams))) {
    mu <- level + slope * exams$t[i]
    sd <- noise_sd(big, mu)
    if (!is.null(p$tau_visit)) sd <- sqrt(sd^2 + big$tau_visit^2)
    if (!is.null(p$delta) && exams$first[i]) mu <- mu - big$delta
    e <- (exams$y[i] - mu) / sd
    weight <- weight + (if (is.null(p$nu)) stats::dnorm(e, log = TRUE) else stats::dt(e, big$nu, log = TRUE)) - log(sd)
  }
  weight <- matrix(weight, s)
  weight <- exp(weight - apply(weight, 1, max))
  weight <- weight / rowSums(weight)
  pick <- max.col(log(weight) - log(-log(matrix(stats::runif(length(weight)), s))), "first")
  at <- cbind(seq_len(s), pick)
  list(level = matrix(level, s)[at], slope = matrix(slope, s)[at], effective = mean(1 / rowSums(weight^2)))
}

#' Forecast eyes of patients who were not used for training
#' @param draws Population draws; training_patients says who they came from.
#' @param landmarks,history As in forecast_mixed(). Neither may hold a target value.
#' @return components: one normal distribution per eye and draw. slopes: summary of each eye's slope.
forecast_bayes <- function(draws, training_patients, landmarks, history, use = c("own_eye", "both_eyes"),
                           flexible = FALSE, proposals = 50, keep_slopes = FALSE) {
  use <- match.arg(use)
  check_new_patients(list(training_patients = training_patients), landmarks, history)
  history <- history[order(history$eye_id, history$t), ]
  lines_of <- function(h) {
    if (nrow(h) == 0) return(NULL)
    out <- eye_lines(data.frame(patient_id = h$patient_id, eye_id = h$eye_id, t = h$t, y = h$y))
    split(out, factor(out$eye_id, landmarks$eye_id))
  }
  own <- lines_of(history[history$same_eye, ])
  other <- if (use == "both_eyes") lines_of(history[!history$same_eye, ]) else NULL
  exams <- if (flexible) split(history[history$same_eye, ], factor(history$eye_id[history$same_eye], landmarks$eye_id)) else NULL
  rows <- lapply(seq_len(nrow(landmarks)), function(i) {
    id <- landmarks$eye_id[i]
    ahead <- landmarks$target_t[i]
    second <- if (is.null(other) || nrow(other[[id]]) == 0) NULL else other[[id]]
    if (flexible) {
      h <- exams[[id]]
      h$first <- seq_len(nrow(h)) == 1
      line <- condition_flexible(draws, h, own[[id]], proposals)
      mean <- line$level + line$slope * ahead
      sd <- noise_sd(draws, mean)
      if (!is.null(draws$tau_visit)) sd <- sqrt(sd^2 + draws$tau_visit^2)
      if (!is.null(draws$nu)) sd <- sd / sqrt(stats::rgamma(length(sd), draws$nu / 2, draws$nu / 2))
      slope <- line$slope
      effective <- line$effective
    } else {
      line <- condition_line(draws, own[[id]], second)
      mean <- line$level + line$slope * ahead
      sd <- sqrt(line$covariance$a + 2 * ahead * line$covariance$b + ahead^2 * line$covariance$c + draws$sigma^2)
      slope <- line$slope + sqrt(line$covariance$c) * stats::rnorm(length(mean))
      effective <- NA_real_
    }
    ends <- stats::quantile(slope, c(0.025, 0.5, 0.975), names = FALSE)
    list(
      components = data.frame(eye_id = id, draw = seq_along(mean), mean = mean, sd = sd),
      slope = data.frame(eye_id = id, slope_mean = mean(slope), slope_median = ends[2], slope_sd = stats::sd(slope), slope_low = ends[1],
        slope_high = ends[3], fast_probability = mean(slope < -1), effective_proposals = effective),
      draws = if (keep_slopes) slope
    )
  })
  list(components = do.call(rbind, lapply(rows, `[[`, "components")), slopes = do.call(rbind, lapply(rows, `[[`, "slope")),
    slope_draws = lapply(rows, `[[`, "draws"))
}

#' Share of eyes whose true slope is below a cut-off, for each draw
fast_share <- function(p, cut = -1) {
  spread <- sqrt(p$tau_patient2^2 + p$tau_eye2^2)
  u <- (p$rate + p$lambda - cut) / spread    # above 0 if the cut-off lies below the Gaussian mean
  gaussian <- stats::pnorm(u, lower.tail = FALSE)
  r <- spread / p$lambda
  tail <- exp(-u * r + r^2 / 2 + stats::pnorm(u - r, log.p = TRUE))
  ifelse(p$lambda > 0 & r < 1e4, gaussian + tail, gaussian)
}

#' CRPS of a sample. Used in simulations; real forecasts are scored in Python.
crps_sample <- function(sample, y) {
  x <- sort(sample)
  n <- length(x)
  mean(abs(x - y)) - sum((2 * seq_len(n) - n - 1) * x) / n^2
}
