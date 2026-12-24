# M6: pointwise censored model on a small subset. A feasibility study.

#' @param points patient_id, eye_id, visit, location, t, y and floor (TRUE at 0 dB).
pointwise_data <- function(points, censored = TRUE) {
  points <- points[order(points$floor, points$patient_id, points$eye_id, points$visit, points$location), ]
  number <- function(x) as.integer(factor(x, unique(x)))
  spot <- number(paste(points$eye_id, points$location))
  visit <- number(paste(points$eye_id, points$visit))
  eye <- number(points$eye_id)
  first <- !duplicated(spot)
  seen <- !points$floor
  visit_t <- points$t[!duplicated(visit)]
  visit_eye <- eye[!duplicated(visit)]
  list(
    N = sum(seen), C = sum(!seen), P = length(unique(points$patient_id)), E = max(eye), L = length(unique(points$location)), A = max(spot), V = max(visit),
    y = points$y[seen], spot = spot[seen], visit = visit[seen],
    spot_floor = as.array(spot[!seen]), visit_floor = as.array(visit[!seen]),
    spot_eye = eye[first], spot_location = as.integer(factor(points$location))[first], visit_eye = visit_eye, visit_t = visit_t - stats::ave(visit_t, visit_eye),
    patient = as.array(number(points$patient_id)[!duplicated(eye)]), censored = as.integer(censored)
  )
}

pointwise_parameters <- c("level", "rate", "tau_patient", "tau_eye", "tau_region", "tau_location", "tau_visit", "sigma")

pointwise_start <- function(data) {
  list(
    level = 20 + stats::rnorm(1), rate = -0.3 + 0.1 * stats::rnorm(1), region = rep(0, data$L), tau_patient = c(3, 0.3), tau_eye = c(3, 0.3), tau_region = 2,
    tau_location = 5, tau_visit = 0.7, sigma = 2.5, z_level = as.array(stats::rnorm(data$P, 0, 0.1)), z_rate = as.array(stats::rnorm(data$P, 0, 0.1)),
    eye_level = as.array(20 + stats::rnorm(data$E)), z_slope = as.array(stats::rnorm(data$E, 0, 0.1)), a = 20 + stats::rnorm(data$A), m = -0.3 * data$visit_t + stats::rnorm(data$V, 0, 0.3)
  )
}

#' Made-up eyes with known values, measured at 0 dB whenever the true reading falls below it
simulate_pointwise <- function(p, patients, locations, exams) {
  design <- simulate_design(patients, minimum = exams, extra = 1)
  eyes <- design[!duplicated(design$eye_id), c("patient_id", "eye_id")]
  who <- match(eyes$patient_id, unique(eyes$patient_id))
  n <- nrow(eyes)
  level <- p$level + p$tau_patient1 * stats::rnorm(patients)[who] + p$tau_eye1 * stats::rnorm(n)
  slope <- p$rate + p$tau_patient2 * stats::rnorm(patients)[who] + p$tau_eye2 * stats::rnorm(n)
  region <- p$tau_region * stats::rnorm(locations)
  a <- matrix(level, n, locations) + matrix(region, n, locations, byrow = TRUE) + p$tau_location * stats::rnorm(n * locations)
  e <- match(design$eye_id, eyes$eye_id)
  visit <- stats::ave(design$t, design$eye_id, FUN = seq_along)
  latent <- a[e, ] + slope[e] * (design$t - stats::ave(design$t, design$eye_id)) + p$tau_visit * stats::rnorm(nrow(design)) + p$sigma * stats::rnorm(nrow(design) * locations)
  out <- data.frame(design[c("patient_id", "eye_id", "t")], visit = visit)[rep(seq_len(nrow(design)), locations), ]
  out$location <- rep(seq_len(locations), each = nrow(design))
  out$y <- pmax(as.vector(latent), 0)
  out$floor <- out$y <= 0
  row.names(out) <- NULL
  attr(out, "slope") <- stats::setNames(slope, eyes$eye_id)
  out
}

fit_pointwise <- function(model, points, censored, rule, seed) {
  data <- pointwise_data(points, censored)
  fit <- sample_posterior(model, data, rule, seed, c(pointwise_parameters, "slope"), 4, pointwise_start)
  fit$eyes <- unique(points$eye_id[order(points$floor, points$patient_id, points$eye_id, points$visit, points$location)])
  fit$size <- data.frame(patients = data$P, eyes = data$E, exams = data$V, values = data$N + data$C, at_floor = data$C / (data$N + data$C))
  fit
}
