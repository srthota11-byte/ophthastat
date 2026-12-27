import type { PowerData, TrialData } from "./data";
import { num, percent } from "./format";

/** What the simulation found for one target power. All counts are people or exams of the whole trial. */
export type Size = {
  per_arm: number | null;
  low: number | null;
  high: number | null;
  randomised: number | null;
  screened: number | null;
  exams_before: number | null;
  exams_trial: number | null;
  exams_total: number | null;
  randomised_ratio: number | null;
  exams_ratio: number | null;
  note: string | null;
};

/** One simulated design analyzed by one estimator. */
export type Trial = {
  id: string;
  study: string;
  design: string;
  planned: boolean;
  effect: string;
  noise: string;
  schedule: string;
  endpoint: string;
  strategy: string;
  share: number;
  dropout: string;
  other: string;
  estimator: string;
  exams: number;
  months: number;
  months_before: number | null;
  score_r2: number | null;
  check_per_arm: number;
  type_i: number | null;
  type_i_low: number | null;
  type_i_high: number | null;
  type_i_replicates: number | null;
  recheck: number | null;
  recheck_low: number | null;
  recheck_high: number | null;
  recheck_replicates: number | null;
  status: "passes" | "outside once" | "inflated" | "wrong";
  share_is: "power" | "false claims";
  checked_in: string | null;
  truth: number | null;
  bias: number | null;
  bias_mcse: number | null;
  bias_percent: number | null;
  coverage: number | null;
  coverage_mcse: number | null;
  significant: number | null;
  significant_mcse: number | null;
  fit_replicates: number | null;
  failed: number | null;
  size80: Size | null;
  size90: Size | null;
  unit: string | null;
};

export function unpack(data: TrialData): Trial[] {
  const size = (cells: unknown) =>
    cells ? Object.fromEntries((cells as unknown[]).map((v, i) => [data.size_columns[i]!, v])) : null;
  return data.rows.map((row) => {
    const trial = Object.fromEntries(row.map((v, i) => [data.columns[i]!, v]));
    return { ...trial, size80: size(trial.size80), size90: size(trial.size90) } as unknown as Trial;
  });
}

export const FILTERS = [
  { key: "study", label: "Study" },
  { key: "effect", label: "Assumed treatment effect" },
  { key: "noise", label: "Measurement variability" },
  { key: "schedule", label: "Visit schedule" },
  { key: "endpoint", label: "Endpoint" },
  { key: "strategy", label: "Enrichment strategy" },
  { key: "share", label: "Share of screened people selected" },
  { key: "dropout", label: "Dropout" },
  { key: "estimator", label: "Estimator" },
  { key: "other", label: "Other assumptions" },
] as const;
export type FilterKey = (typeof FILTERS)[number]["key"];
export type Filters = Partial<Record<FilterKey, string>>;

/** The page opens on the study's base case, with every enrichment strategy visible. */
export const DEFAULTS: Filters = {
  study: "6b",
  effect: "slowing_30",
  noise: "0.94",
  schedule: "even_9_24",
  endpoint: "md",
  dropout: "random_10",
  estimator: "mixed",
  other: "base",
};

const value = (trial: Trial, key: FilterKey) => String(trial[key]);

export function match(trials: Trial[], filters: Filters): Trial[] {
  const set = Object.entries(filters).filter(([, wanted]) => wanted) as [FilterKey, string][];
  return trials.filter((trial) => set.every(([key, wanted]) => value(trial, key) === wanted));
}

/** For each filter, the values that still have a simulated design, given all other filters. */
export function available(trials: Trial[], filters: Filters): Record<FilterKey, Set<string>> {
  return Object.fromEntries(
    FILTERS.map(({ key }) => [
      key,
      new Set(match(trials, { ...filters, [key]: undefined }).map((trial) => value(trial, key))),
    ]),
  ) as Record<FilterKey, Set<string>>;
}

export function options(data: TrialData, trials: Trial[], key: FilterKey): { value: string; label: string }[] {
  const present = new Set(trials.map((trial) => value(trial, key)));
  if (key === "share")
    return [...present]
      .sort((a, b) => Number(b) - Number(a))
      .map((v) => ({ value: v, label: v === "1" ? "Everyone" : `Best ${percent(Number(v), 0)}` }));
  return Object.entries(data.names[key]!)
    .filter(([v]) => present.has(v))
    .map(([v, label]) => ({ value: v, label }));
}

export function readFilters(query: URLSearchParams): Filters {
  const given = FILTERS.filter(({ key }) => query.has(key));
  if (!given.length && !query.has("all")) return DEFAULTS;
  return Object.fromEntries(given.map(({ key }) => [key, query.get(key)!]));
}

/** May the share of significant trials be read as power? */
export const validPower = (trial: Trial) =>
  trial.status !== "inflated" && trial.status !== "wrong" && trial.share_is === "power";

export const STATUS: Record<Trial["status"], string> = {
  passes: "Kept near 5%",
  "outside once": "Outside the band once, inside when repeated",
  inflated: "Inflated: not valid power",
  wrong: "Wrong on purpose: not valid power",
};

/** Why there is no sample size, or null if there is one. */
export function noSize(trial: Trial, power: "80" | "90"): string | null {
  if (trial.status === "inflated" || trial.status === "wrong")
    return "Withheld, because the test does not keep its false-positive rate";
  if (trial.share_is !== "power") return "None, because the endpoint has no effect to find";
  const size = trial[`size${power}`];
  if (!size) return "No size was searched for this design";
  if (size.per_arm === null) return `Not reached within the simulated sizes${range(size.note)}`;
  return null;
}

/** "above the simulated sizes, 245 to 1515 per arm" becomes ", 245 to 1,515 per arm". */
function range(note: string | null): string {
  const numbers = note?.match(/(\d+) to (\d+) per arm/);
  return numbers ? `, ${num(Number(numbers[1]), 0)} to ${num(Number(numbers[2]), 0)} per arm` : "";
}

export type PowerPoint = { per_arm: number; power: number; low: number; high: number; replicates: number };

export function curve(data: PowerData, trial: Trial): PowerPoint[] {
  if (!validPower(trial)) return [];
  return (data.curves[trial.id] ?? []).map(([per_arm, power, low, high, replicates]) => ({
    per_arm,
    power,
    low,
    high,
    replicates,
  }));
}
