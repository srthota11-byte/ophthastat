// M5 and the exploratory extensions (docs/PHASE_3_SPECIFICATION.md, sections 9 and 10).
//
// The lines of patients and eyes are those of M4. The measurement model is richer, so each eye's
// line and each patient's line are sampled. They are written as their conditional mean and SD under
// a Gaussian approximation, given the other parameters, plus standardised deviations z. That only
// changes the coordinates (the Jacobian is included) and removes the funnels of small variances.
// The exponential w of each patient is sampled too, so that everything else is Gaussian given w.
//
//   y = line(t) - delta [first exam] + (visit effect) + e
//   log SD(e) = log sigma + kappa1 s + kappa2 s^2,  s = (-line(t) - 7) / 10
//
// The SD depends on the true level, not on the noisy measurement.
functions {
  // Bivariate normal lines, summed over rows
  real bivariate_lpdf(vector r1, vector r2, vector tau, real rho) {
    vector[rows(r1)] e1 = r1 / tau[1];
    vector[rows(r1)] e2 = r2 / tau[2];
    real k = 1 - square(rho);
    return -rows(r1) * (log(tau[1]) + log(tau[2]) + 0.5 * log(k) + log(2 * pi()))
           - 0.5 * (dot_self(e1) - 2 * rho * dot_product(e1, e2) + dot_self(e2)) / k;
  }
}
data {
  int<lower=1> N;                         // exams, ordered by eye
  int<lower=1> E;
  int<lower=1> P;
  vector[N] y;
  vector[N] t;
  vector<lower=0, upper=1>[N] first;      // first retained exam of the eye
  array[N] int<lower=1, upper=E> eye;
  array[P] int<lower=1, upper=E> eye1;
  array[P] int<lower=1, upper=E + 1> eye2;
  // Exams of both eyes on one day; both rows of a pair, and rows without a pair
  int<lower=0> N_pairs;
  array[N_pairs, 2] int<lower=1, upper=N> pairs;
  array[N - 2 * N_pairs] int<lower=1, upper=N> alone;
  array[E] int<lower=1, upper=P> patient;
  // Least-squares line and scaled covariance of each eye. They only place the coordinates.
  vector[E] a_hat;
  vector[E] s_hat;
  vector[E] c11;
  vector[E] c12;
  vector[E] c22;
  vector[E] typical_level;                // mean of the eye's exams
  int<lower=0, upper=1> skewed;
  int<lower=0, upper=1> learning;
  int<lower=0, upper=1> level_noise;
  int<lower=0, upper=1> heavy_tails;
  int<lower=0, upper=1> visit_effect;     // only with Gaussian errors
  real level_mean;
  real<lower=0> level_sd;
  real rate_mean;
  real<lower=0> rate_sd;
  real<lower=0> intercept_sd_scale;
  real<lower=0> slope_sd_scale;
  real<lower=0> skew_scale;
  real<lower=0> sigma_scale;
  real<lower=0> correlation_shape;
  real<lower=0> learning_scale;
  real<lower=0> level_noise_scale;
  real<lower=0> visit_scale;
}
transformed data {
  if (heavy_tails && visit_effect) reject("heavy tails and visit effects are not combined");
}
parameters {
  real level;
  real rate;
  vector<lower=0>[2] tau_patient;
  vector<lower=0>[2] tau_eye;
  real<lower=-1, upper=1> rho_patient;
  real<lower=-1, upper=1> rho_eye;
  array[skewed] real<lower=0> lambda;
  real<lower=0> sigma;                    // SD at a level of -7 dB (scale, with heavy tails)
  array[learning] real delta;
  vector[2 * level_noise] kappa;
  array[heavy_tails] real<lower=2> nu;
  array[visit_effect] real<lower=0> tau_visit;
  vector<lower=0>[skewed ? P : 0] w;
  matrix[P, 2] z_patient;
  matrix[E, 2] z_eye;
}
transformed parameters {
  vector[P] patient_level;
  vector[P] patient_slope;
  vector[E] eye_level;
  vector[E] eye_slope;
  real log_jacobian;
  // Mean slope of each patient given w
  vector[P] rate_given_w = skewed ? rate + lambda[1] * (1 - w) : rep_vector(rate, P);
  {
    // Approximate noise variance of each eye
    vector[E] v = rep_vector(square(sigma), E);
    real u11 = square(tau_patient[1]);
    real u12 = rho_patient * tau_patient[1] * tau_patient[2];
    real u22 = square(tau_patient[2]);
    real udet = u11 * u22 - square(u12);
    real v11 = square(tau_eye[1]);
    real v12 = rho_eye * tau_eye[1] * tau_eye[2];
    real v22 = square(tau_eye[2]);
    if (level_noise) {
      vector[E] s = (-typical_level - 7) / 10;
      v = v .* exp(2 * (kappa[1] * s + kappa[2] * square(s)));
    }
    if (heavy_tails) v *= nu[1] / (nu[1] - 2);
    if (visit_effect) v += square(tau_visit[1]);
    vector[E] n11 = v .* c11;
    vector[E] n12 = v .* c12;
    vector[E] n22 = v .* c22;
    vector[E] det = (v11 + n11) .* (v22 + n22) - square(v12 + n12);
    vector[E + 1] p11 = append_row((v22 + n22) ./ det, 0);
    vector[E + 1] p12 = append_row(-(v12 + n12) ./ det, 0);
    vector[E + 1] p22 = append_row((v11 + n11) ./ det, 0);
    vector[E + 1] g1 = append_row(p11[1 : E] .* a_hat + p12[1 : E] .* s_hat, 0);
    vector[E + 1] g2 = append_row(p12[1 : E] .* a_hat + p22[1 : E] .* s_hat, 0);
    vector[P] A11 = u22 / udet + p11[eye1] + p11[eye2];
    vector[P] A12 = -u12 / udet + p12[eye1] + p12[eye2];
    vector[P] A22 = u11 / udet + p22[eye1] + p22[eye2];
    vector[P] Adet = A11 .* A22 - square(A12);
    vector[P] f1 = (u22 * level - u12 * rate_given_w) / udet + g1[eye1] + g1[eye2];
    vector[P] f2 = (u11 * rate_given_w - u12 * level) / udet + g2[eye1] + g2[eye2];
    vector[P] q = sqrt(A22 ./ Adet);
    patient_level = (A22 .* f1 - A12 .* f2) ./ Adet + q .* z_patient[ : , 1];
    patient_slope = (A11 .* f2 - A12 .* f1) ./ Adet - A12 ./ Adet ./ q .* z_patient[ : , 1]
                    + z_patient[ : , 2] ./ sqrt(A22);
    log_jacobian = -0.5 * sum(log(Adet));
    // Eye lines given the patient line: V (V + N)^-1 weights
    vector[E] d1 = a_hat - patient_level[patient];
    vector[E] d2 = s_hat - patient_slope[patient];
    vector[E] h1 = p11[1 : E] .* d1 + p12[1 : E] .* d2;
    vector[E] h2 = p12[1 : E] .* d1 + p22[1 : E] .* d2;
    vector[E] w11 = v11 - (square(v11) * p11[1 : E] + 2 * v11 * v12 * p12[1 : E] + square(v12) * p22[1 : E]);
    vector[E] w12 = v12 - (v11 * v12 * p11[1 : E] + (v11 * v22 + square(v12)) * p12[1 : E] + v12 * v22 * p22[1 : E]);
    // det(W) = det(V) det(N) / det(V + N)
    vector[E] wdet = (v11 * v22 - square(v12)) * square(v) .* (c11 .* c22 - square(c12)) ./ det;
    vector[E] l11 = sqrt(w11);
    eye_level = patient_level[patient] + v11 * h1 + v12 * h2 + l11 .* z_eye[ : , 1];
    eye_slope = patient_slope[patient] + v12 * h1 + v22 * h2 + w12 ./ l11 .* z_eye[ : , 1]
                + sqrt(wdet) ./ l11 .* z_eye[ : , 2];
    log_jacobian += 0.5 * sum(log(wdet));
  }
}
model {
  vector[N] mu = eye_level[eye] + eye_slope[eye] .* t;
  vector[N] sd_e;
  level ~ normal(level_mean, level_sd);
  rate ~ normal(rate_mean, rate_sd);
  tau_patient ~ normal(0, [intercept_sd_scale, slope_sd_scale]');
  tau_eye ~ normal(0, [intercept_sd_scale, slope_sd_scale]');
  lambda ~ normal(0, skew_scale);
  sigma ~ normal(0, sigma_scale);
  target += (correlation_shape - 1) * (log1m(square(rho_patient)) + log1m(square(rho_eye)));
  delta ~ normal(0, learning_scale);
  if (level_noise) kappa ~ normal(0, [level_noise_scale, 0.4 * level_noise_scale]');
  if (heavy_tails) nu[1] - 2 ~ gamma(2, 0.1);
  tau_visit ~ normal(0, visit_scale);
  w ~ exponential(1);
  target += log_jacobian;
  target += bivariate_lpdf(patient_level - level | patient_slope - rate_given_w, tau_patient, rho_patient);
  target += bivariate_lpdf(eye_level - patient_level[patient] | eye_slope - patient_slope[patient], tau_eye, rho_eye);
  if (level_noise) {
    vector[N] s = (-mu - 7) / 10;
    sd_e = sigma * exp(kappa[1] * s + kappa[2] * square(s));
  } else {
    sd_e = rep_vector(sigma, N);
  }
  if (learning) mu -= delta[1] * first;
  if (heavy_tails) {
    y ~ student_t(nu[1], mu, sd_e);
  } else if (visit_effect) {
    real v = square(tau_visit[1]);
    y[alone] ~ normal(mu[alone], sqrt(square(sd_e[alone]) + v));
    if (N_pairs > 0) {
      vector[N_pairs] e1 = y[pairs[ : , 1]] - mu[pairs[ : , 1]];
      vector[N_pairs] e2 = y[pairs[ : , 2]] - mu[pairs[ : , 2]];
      vector[N_pairs] v1 = square(sd_e[pairs[ : , 1]]) + v;
      vector[N_pairs] v2 = square(sd_e[pairs[ : , 2]]) + v;
      vector[N_pairs] d = v1 .* v2 - square(v);
      target += -0.5 * sum(log(d) + (v2 .* square(e1) - 2 * v * e1 .* e2 + v1 .* square(e2)) ./ d);
    }
  } else {
    y ~ normal(mu, sd_e);
  }
}
generated quantities {
  real patient_slope_sd = sqrt(square(tau_patient[2]) + (skewed ? square(lambda[1]) : 0));
  real total_slope_sd = sqrt(square(patient_slope_sd) + square(tau_eye[2]));
  real slope_skewness = skewed ? -2 * pow(lambda[1] / total_slope_sd, 3) : 0;
}
