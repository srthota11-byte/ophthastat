// M3 with every random effect sampled. Used only to check core.stan and to compare
// centred and non-centred forms on synthetic data.
data {
  int<lower=1> N;
  int<lower=1> E;
  int<lower=1> P;
  vector[N] y;
  vector[N] t;
  array[N] int<lower=1, upper=E> eye;
  array[E] int<lower=1, upper=P> patient;
  int<lower=0, upper=1> centred;
  real level_mean;
  real<lower=0> level_sd;
  real rate_mean;
  real<lower=0> rate_sd;
  real<lower=0> intercept_sd_scale;
  real<lower=0> slope_sd_scale;
  real<lower=0> sigma_scale;
  real<lower=0> correlation_shape;
}
parameters {
  real level;
  real rate;
  vector<lower=0>[2] tau_patient;
  vector<lower=0>[2] tau_eye;
  real<lower=-1, upper=1> rho_patient;
  real<lower=-1, upper=1> rho_eye;
  real<lower=0> sigma;
  array[P] vector[2] a;                   // patient lines (centred) or standard normals
  array[E] vector[2] b;                   // eye lines (centred) or standard normals
}
model {
  matrix[2, 2] L_patient = [[tau_patient[1], 0],
                            [rho_patient * tau_patient[2], tau_patient[2] * sqrt(1 - square(rho_patient))]];
  matrix[2, 2] L_eye = [[tau_eye[1], 0], [rho_eye * tau_eye[2], tau_eye[2] * sqrt(1 - square(rho_eye))]];
  vector[2] population = [level, rate]';
  array[E] vector[2] line;
  vector[E] eye_level;
  vector[E] eye_slope;
  level ~ normal(level_mean, level_sd);
  rate ~ normal(rate_mean, rate_sd);
  tau_patient ~ normal(0, [intercept_sd_scale, slope_sd_scale]');
  tau_eye ~ normal(0, [intercept_sd_scale, slope_sd_scale]');
  sigma ~ normal(0, sigma_scale);
  target += (correlation_shape - 1) * (log1m(square(rho_patient)) + log1m(square(rho_eye)));
  if (centred) {
    a ~ multi_normal_cholesky(population, L_patient);
    b ~ multi_normal_cholesky(a[patient], L_eye);
    line = b;
  } else {
    for (i in 1 : P) a[i] ~ std_normal();
    for (j in 1 : E) {
      b[j] ~ std_normal();
      line[j] = population + L_patient * a[patient[j]] + L_eye * b[j];
    }
  }
  for (j in 1 : E) {
    eye_level[j] = line[j][1];
    eye_slope[j] = line[j][2];
  }
  y ~ normal(eye_level[eye] + eye_slope[eye] .* t, sigma);
}
