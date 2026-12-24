// M3 and M4 (docs/PHASE_3_SPECIFICATION.md, section 3).
//
//   y = (b0 + u0 + v0) + (b1 + u1 + v1 + lambda (1 - w)) t + e
//   (u0, u1) ~ N(0, U) per patient, (v0, v1) ~ N(0, V) per eye, w ~ Exponential(1) per patient
//
// lambda = 0 gives M3. Since E(w) = 1, b1 stays the mean slope in both models.
// All patient and eye effects are integrated out exactly. An eye enters through its least-squares
// line, the scaled covariance of that line, and its residual sum of squares, which together are
// sufficient. With covariates, b0 and b1 become linear in the columns of X (used for GRAPE).
functions {
#include lines.stanfunctions
}
data {
  int<lower=1> K;                         // columns of X; the first is 1
  int<lower=1> E;                         // eyes
  int<lower=1> P;                         // patients
  matrix[E, K] X;
  vector[E] a_hat;                        // least-squares level at t = 0
  vector[E] s_hat;                        // least-squares slope
  vector[E] c11;                          // (Z'Z)^-1
  vector[E] c12;
  vector[E] c22;
  real<lower=0> rss;                      // residual sum of squares, all eyes
  int<lower=0> rss_df;
  array[P] int<lower=1, upper=E> eye1;
  array[P] int<lower=1, upper=E + 1> eye2;  // E + 1 if the patient has one eye here
  int<lower=0, upper=1> skewed;
  vector[K] level_mean;
  vector<lower=0>[K] level_sd;
  vector[K] rate_mean;
  vector<lower=0>[K] rate_sd;
  real<lower=0> intercept_sd_scale;
  real<lower=0> slope_sd_scale;
  real<lower=0> skew_scale;
  real<lower=0> sigma_scale;
  real<lower=0> correlation_shape;        // LKJ shape
  int<lower=0, upper=1> use_data;         // 0 samples the prior
}
transformed data {
  real log_2pi_terms = -(E + 0.5 * rss_df) * log(2 * pi());
}
parameters {
  vector[K] level;
  vector[K] rate;
  vector<lower=0>[2] tau_patient;         // SDs of level and of the Gaussian part of the slope
  vector<lower=0>[2] tau_eye;
  real<lower=-1, upper=1> rho_patient;
  real<lower=-1, upper=1> rho_eye;
  array[skewed] real<lower=0> lambda;     // SD of the exponential part, dB per year
  real<lower=0> sigma;
}
model {
  level ~ normal(level_mean, level_sd);
  rate ~ normal(rate_mean, rate_sd);
  tau_patient ~ normal(0, [intercept_sd_scale, slope_sd_scale]');
  tau_eye ~ normal(0, [intercept_sd_scale, slope_sd_scale]');
  lambda ~ normal(0, skew_scale);
  sigma ~ normal(0, sigma_scale);
  // LKJ(shape) for a 2 x 2 correlation matrix
  target += (correlation_shape - 1) * (log1m(square(rho_patient)) + log1m(square(rho_eye)));
  if (use_data) {
    real s2 = square(sigma);
    real shift = skewed ? lambda[1] : 0;
    target += log_2pi_terms - 0.5 * rss_df * log(s2) - 0.5 * rss / s2;
    target += lines_log_density(a_hat - X * level, s_hat - X * rate - shift,
                                square(tau_eye[1]) + s2 * c11,
                                rho_eye * tau_eye[1] * tau_eye[2] + s2 * c12,
                                square(tau_eye[2]) + s2 * c22,
                                tau_patient, rho_patient, shift, skewed, eye1, eye2);
  }
}
generated quantities {
  real patient_slope_sd = sqrt(square(tau_patient[2]) + (skewed ? square(lambda[1]) : 0));
  real total_slope_sd = sqrt(square(patient_slope_sd) + square(tau_eye[2]));
  real slope_skewness = skewed ? -2 * pow(lambda[1] / total_slope_sd, 3) : 0;
  real gamma = (rho_patient * tau_patient[1] * tau_patient[2] + rho_eye * tau_eye[1] * tau_eye[2])
               / (square(tau_patient[1]) + square(tau_eye[1]));
}
