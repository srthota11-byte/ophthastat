import { useEffect, useState } from "react";
import type { EvidenceType } from "./evidence";

type Base = { sources: string[]; evidence: EvidenceType };

export type Claim = {
  evidence: EvidenceType;
  statement: string;
  cohort: string;
  value: string;
  original: string;
  units: string;
  source: string;
  selection: string;
};
export type Claims = { sources: string[]; claims: Record<string, Claim> };

export type Comparison = {
  comparator: string;
  patients: number;
  gain: number;
  gain_low: number;
  gain_high: number;
  p: number;
  p_sign_flip: number;
  r2?: number;
  r2_low?: number;
  r2_high?: number;
};
export type Hypothesis = {
  hypothesis: "H1" | "H2" | "H3";
  comparisons: Comparison[];
  p: number;
  p_holm: number;
  p_sign_flip_holm: number;
  significant: boolean;
  threshold: number;
  conclusion: string;
  conclusion_text: string;
};
export type Confirmatory = Base & {
  units: Record<"H1" | "H2" | "H3", string>;
  finished_utc: string;
  commit: string;
  cohorts: { forecasting: [number, number]; risk: [number, number] };
  hypotheses: Hypothesis[];
  interval_note: string;
};

type Measure = "mae" | "rmse" | "crps" | "bias" | "coverage95";
export type Performance = {
  task: string;
  model: string;
  use: string;
  patients: number;
  eyes: number;
  width95: number;
} & Record<Measure | `${Measure}_low` | `${Measure}_high`, number>;
export type Gain = {
  task: string;
  model: string;
  comparator: string;
  loss: string;
  patients: number;
  gain: number;
  gain_low: number;
  gain_high: number;
};
export type Forecasting = Base & {
  units: Record<string, string>;
  frequentist: Performance[];
  bayesian: Performance[];
  frequentist_gains: Gain[];
  bayesian_gains: Gain[];
  reliability: { by: string; group: string | number; patients: number; eyes: number; median_reliability: number; observed_slope_sd: number; model_slope_sd: number }[];
  bayesian_acceptance: { rule: string; value: string; limit: string; met: boolean }[];
};

export type EstimandKey = "beta_star" | "later" | "b3";
type Bounds = { estimate: number; low: number; high: number };
export type Biomarker = Base & {
  units: string;
  estimates: ({ analysis: string; estimand: EstimandKey | "unadjusted"; patients: number; eyes: number; exams: number; resamples: number } & Bounds)[];
  bayesian: { condition: string; quantity: EstimandKey; mean: number; low: number; high: number; frequentist: number; frequentist_low: number; frequentist_high: number }[];
  checks: ({ check: string; status: string; case: string; estimand: EstimandKey } & Bounds)[];
  intervals: ({ estimand: EstimandKey; interval: string; nominal: number } & Bounds)[];
  scan_error: { error_sd_um: number; estimand: EstimandKey; corrected: number; low: number; high: number }[];
};

export type Joint = Base & {
  units: string;
  lei: { variant: string; change: string; comparison: string; gain: number; low: number; high: number; people: number }[];
  generated: { scenario: string; name: string; comparison: string; gain: number; low: number; high: number; replicates: number }[];
  controls: { scenario: string; name: string; control: string; check: string; value: number; low: number; high: number; limit: number; rule: string; verdict: string }[];
};

export type Packed = { columns: string[]; rows: (string | number | boolean | null | (string | number | null)[])[][] };
export type TrialData = Base &
  Packed & {
    label: string;
    band: [number, number];
    size_columns: string[];
    names: Record<string, Record<string, string>>;
  };
export type PowerData = Base & { columns: string[]; curves: Record<string, [number, number, number, number, number][]> };
export type StressRow = {
  pattern: string;
  method: string;
  delta_control: number | null;
  delta_treated: number | null;
  false_positives: number;
  low: number;
  high: number;
  replicates: number;
  repeated: boolean;
  verdict: "inflated" | "too low" | "within band";
  bias_percent: number;
  coverage: number;
};
export type CorrectionRow = {
  design: string;
  strategy: string;
  fraction: number;
  patients_randomised: number;
  patients_screened: number;
  trial_exams_completed: number;
  before_one_field: number;
  before_two_fields: number;
  total_one_field: number;
  total_two_fields: number;
  ratio_one_field: number;
  ratio_two_fields: number;
};
export type StressData = Base & {
  band: [number, number];
  patterns: Record<string, string>;
  dropout: StressRow[];
  strategies: Record<string, string>;
  correction: CorrectionRow[];
};

export type Classification = "robust" | "sensitive" | "reversed" | "unresolved";
export type Conclusion = {
  id: string;
  phases: string[];
  text: string;
  threshold: number | null;
  classification: Classification;
  reason: string;
  scenarios: number;
  planned: number;
  not_counted: number;
  lowest: number;
  highest: number;
  checks: string[];
  assumptions: string[];
  evidence: EvidenceType;
  kind: string;
  original: string;
  reading: string;
  limits: string;
  confirmatory: boolean;
  reports: string[];
};
export type Robustness = Base & { conclusions: Conclusion[] };
export type RobustnessEvidence = Base & { columns: string[]; rows: Record<string, (string | number | boolean | null)[][]> };

export type Rebuild = { phase: string; files: number | null; linux: string; linux_level: Level; windows: string; windows_level: Level };
export type Level = "exact" | "numerical" | "statistical" | "outside" | "partial" | "untested" | "not rebuilt";
export type Methods = Base & {
  counts: { dataset: string; patients: number; eyes: number; exams: number }[];
  flow: { cohort: string; step: number; rule: string; patients: number; eyes: number; exams: number }[];
  partitions: { cohort: string; partition: string; patients: number; eyes: number; exams: number }[];
  datasets: Record<string, { title: string; version: string; data_license: string; is_synthetic: string }>;
  reproduction: {
    compared: number;
    inside: number;
    outside: number;
    tables: number;
    rebuilds: Rebuild[];
    outside_detail: { table: string; phase: string; column: string; cells: number; difference: string }[];
  };
};

export type DocumentEntry = { id: string; group: string; title: string; purpose: string; files: { path: string; bytes: number; sha256: string }[] };
export type Documents = Base & { documents: DocumentEntry[] };

type Files = {
  claims: Claims;
  confirmatory: Confirmatory;
  forecasting: Forecasting;
  biomarker: Biomarker;
  joint: Joint;
  trials: TrialData;
  trial_power: PowerData;
  trial_stress: StressData;
  robustness: Robustness;
  robustness_evidence: RobustnessEvidence;
  methods: Methods;
  documents: Documents;
};
export type FileName = keyof Files;

const cache = new Map<FileName, Promise<unknown>>();

/** The only place of the site that requests data: static files of the site itself. */
export function load<K extends FileName>(name: K): Promise<Files[K]> {
  let request = cache.get(name);
  if (!request) {
    request = fetch(`${import.meta.env.BASE_URL}data/${name}.json`).then((response) => {
      if (!response.ok) throw new Error(`data/${name}.json: ${response.status}`);
      return response.json();
    });
    request.catch(() => cache.delete(name));
    cache.set(name, request);
  }
  return request as Promise<Files[K]>;
}

type State<T> = { data: T | null; failed: boolean };

/** Loads a data file. Pass `null` to wait. */
export function useData<K extends FileName>(name: K | null): State<Files[K]> {
  const [state, setState] = useState<State<Files[K]>>({ data: null, failed: false });
  useEffect(() => {
    if (!name) return;
    let current = true;
    load(name).then(
      (data) => current && setState({ data, failed: false }),
      () => current && setState({ data: null, failed: true }),
    );
    return () => {
      current = false;
    };
  }, [name]);
  return state;
}
