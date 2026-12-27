import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import type { PowerData, TrialData } from "./data";
import { available, curve, DEFAULTS, FILTERS, match, noSize, options, readFilters, unpack, validPower } from "./explorer";

const read = (name: string) => JSON.parse(readFileSync(resolve(import.meta.dirname, "../../public/data", name), "utf8"));
const data = read("trials.json") as TrialData;
const powers = read("trial_power.json") as PowerData;
const trials = unpack(data);
const find = (id: string) => trials.find((t) => t.id === id)!;

describe("filters", () => {
  it("open on simulated designs", () => {
    expect(match(trials, DEFAULTS).length).toBeGreaterThan(0);
    expect(match(trials, {})).toHaveLength(data.rows.length);
  });
  it("offer only values that exist, all of them, with a name", () => {
    for (const { key } of FILTERS) {
      const offered = options(data, trials, key);
      expect(new Set(offered.map((o) => o.value))).toEqual(new Set(trials.map((t) => String(t[key]))));
      expect(offered.every((o) => o.label.length > 2)).toBe(true);
    }
  });
  it("mark exactly the choices that lead to a simulated design as available", () => {
    const open = available(trials, DEFAULTS);
    for (const { key } of FILTERS)
      for (const { value } of options(data, trials, key))
        expect(match(trials, { ...DEFAULTS, [key]: value }).length > 0).toBe(open[key].has(value));
  });
  it("return nothing for a combination that was not simulated", () => {
    expect(match(trials, { ...DEFAULTS, noise: "1.97", dropout: "latent_20" })).toEqual([]);
    expect(match(trials, { effect: "slowing_40" })).toEqual([]);
  });
  it("read the address", () => {
    expect(readFilters(new URLSearchParams(""))).toBe(DEFAULTS);
    expect(readFilters(new URLSearchParams("all=1"))).toEqual({});
    expect(readFilters(new URLSearchParams("study=6a&power=90"))).toEqual({ study: "6a" });
  });
});

describe("sizes and power", () => {
  it("are the numbers of the corrected screening count", () => {
    const plain = find("6b/none/mixed").size80!;
    const best = find("6b/risk_weak_25/mixed").size80!;
    expect(plain.randomised).toBe(910);
    expect([best.randomised, best.screened]).toEqual([500, 2000]);
    expect(best.exams_ratio!.toFixed(2)).toBe("1.28");
  });
  it("are withheld when the false-positive rate is inflated", () => {
    const bad = trials.filter((t) => t.status === "inflated" || t.status === "wrong");
    expect(bad.length).toBeGreaterThan(0);
    for (const t of bad) {
      expect(validPower(t)).toBe(false);
      expect(noSize(t, "80")).toMatch(/Withheld/);
      expect(curve(powers, t)).toEqual([]);
    }
  });
  it("are never called power where there is no effect to find", () => {
    const none = trials.filter((t) => t.share_is === "false claims");
    expect(none.length).toBeGreaterThan(0);
    for (const t of none) {
      expect(validPower(t)).toBe(false);
      expect(noSize(t, "80")).toMatch(/no effect to find|Withheld/);
    }
  });
  it("say so when the target was not reached", () => {
    const t = trials.find((x) => validPower(x) && x.size90 && x.size90.per_arm === null)!;
    expect(noSize(t, "90")).toMatch(/^Not reached within the simulated sizes, [\d,]+ to [\d,]+ per arm$/);
  });
  it("come from the simulated points only", () => {
    const t = find("6b/none/mixed");
    expect(curve(powers, t).map((p) => p.per_arm)).toEqual(powers.curves[t.id]!.map((p) => p[0]));
  });
  it("carry their simulation error", () => {
    for (const t of trials.filter((x) => x.bias !== null)) expect(t.bias_mcse).not.toBeNull();
    for (const t of trials.filter((x) => x.type_i !== null)) expect(t.type_i_high).toBeGreaterThan(t.type_i_low!);
  });
});
