// M6, feasibility study (docs/PHASE_3_SPECIFICATION.md, section 10).
//
//   y* = a[location of an eye] + s[eye] t + h[visit of an eye] + e,   y = max(y*, 0)
//   a ~ N(level + region[location] + u0[patient] + v0[eye], tau_location)
//   s ~ N(rate + u1[patient], tau_slope)
//
// Values at the floor of the instrument (0 dB) are left-censored. censored = 0 treats them as exact.
data {
  int<lower=1> N;                                    // seen values, sorted before the floor values
  int<lower=0> C;                                    // values at the floor
  int<lower=1> P;
  int<lower=1> E;
  int<lower=1> L;                                    // locations of the grid
  int<lower=1> A;                                    // locations of all eyes
  int<lower=1> V;                                    // visits of all eyes
  vector[N] y;
  vector[N] t;
  array[N] int<lower=1, upper=A> spot;
  array[N] int<lower=1, upper=V> visit;
  vector[C] t_floor;
  array[C] int<lower=1, upper=A> spot_floor;
  array[C] int<lower=1, upper=V> visit_floor;
  array[A] int<lower=1, upper=E> spot_eye;
  array[A] int<lower=1, upper=L> spot_location;
  array[V] int<lower=1, upper=E> visit_eye;
  array[E] int<lower=1, upper=P> patient;
  int<lower=0, upper=1> censored;
}
parameters {
  real level;
  real rate;
  sum_to_zero_vector[L] region;
  vector<lower=0>[2] tau_patient;                    // level, slope
  vector<lower=0>[2] tau_eye;
  real<lower=0> tau_region;
  real<lower=0> tau_location;
  real<lower=0> tau_visit;
  real<lower=0> sigma;
  vector[P] z_level;
  vector[P] z_rate;
  vector[E] eye_level;
  vector[E] z_slope;
  vector[A] a;
  vector[V] z_visit;
}
transformed parameters {
  vector[E] slope = rate + tau_patient[2] * z_rate[patient] + tau_eye[2] * z_slope;
}
model {
  vector[V] h = tau_visit * z_visit;
  level ~ normal(20, 10);
  rate ~ normal(-0.3, 0.5);
  tau_patient[1] ~ normal(0, 5);
  tau_eye[1] ~ normal(0, 5);
  tau_patient[2] ~ normal(0, 0.5);
  tau_eye[2] ~ normal(0, 0.5);
  tau_region ~ normal(0, 5);
  tau_location ~ normal(0, 10);
  tau_visit ~ normal(0, 1);
  sigma ~ normal(0, 5);
  region ~ normal(0, tau_region);
  z_level ~ std_normal();
  z_rate ~ std_normal();
  z_slope ~ std_normal();
  z_visit ~ std_normal();
  eye_level ~ normal(level + tau_patient[1] * z_level[patient], tau_eye[1]);
  a ~ normal(eye_level[spot_eye] + region[spot_location], tau_location);
  y ~ normal(a[spot] + slope[spot_eye[spot]] .* t + h[visit], sigma);
  if (C > 0) {
    vector[C] mu = a[spot_floor] + slope[spot_eye[spot_floor]] .* t_floor + h[visit_floor];
    if (censored) target += normal_lcdf(rep_vector(0, C) | mu, sigma);
    else target += normal_lupdf(rep_vector(0, C) | mu, sigma);
  }
}
