import { describe, expect, it } from "vitest";
import { bytes, count, estimate, interval, num, percent, pValue } from "./format";
import { toCsv } from "./csv";

describe("numbers", () => {
  it("rounds once and uses a real minus sign", () => {
    expect(num(-0.02365, 3)).toBe("−0.024");
    expect(num(0.1614413, 4)).toBe("0.1614");
    expect(num(12992, 0)).toBe("12,992");
  });
  it("shows a sign only when asked, and never on a rounded zero", () => {
    expect(num(0.178, 3, true)).toBe("+0.178");
    expect(num(0.00001, 3, true)).toBe("0.000");
    expect(num(-0.00001, 3)).toBe("0.000");
  });
  it("does not invent missing values", () => {
    expect(num(null, 2)).toBe("n/a");
    expect(percent(undefined)).toBe("n/a");
    expect(count(null)).toBe("n/a");
  });
  it("writes estimates with their interval", () => {
    expect(estimate(0.1614, 0.0727, 0.2601, 3)).toBe("0.161 (0.073 to 0.260)");
    expect(interval(-0.0237, 0.0474, 3)).toBe("−0.024 to 0.047");
    expect(percent(0.109175)).toBe("10.9%");
  });
  it("keeps small p-values apart from zero", () => {
    expect(pValue(1.7e-18)).toBe("< 0.0001");
    expect(pValue(0.0026543)).toBe("0.0027");
  });
  it("names file sizes", () => {
    expect(bytes(950)).toBe("950 B");
    expect(bytes(1_234_567)).toBe("1.2 MB");
  });
});

it("writes CSV with full precision and quotes where needed", () => {
  expect(toCsv(["a", "b"], [["x, y", 0.1614413278], [null, 'say "so"']])).toBe('a,b\n"x, y",0.1614413278\n,"say ""so"""\n');
});
