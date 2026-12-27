import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, it } from "vitest";
import { scan } from "./scan-build.mjs";

const folder = (name, text) => {
  const path = mkdtempSync(join(tmpdir(), "scan-"));
  writeFileSync(join(path, name), text);
  return path;
};

it.each([
  ["a.js", `const t = "ghp_${"a1".repeat(18)}"`],
  ["a.js", 'const o = { apiKey: "not-a-real-one" }'],
  ["a.json", '{"patient_id": 7}'],
  ["a.json", '{"file": "data/protected/x"}'],
  ["a.html", "someone@example.com"],
  ["a.js", "/home/somebody/project"],
  ["a.csv", "x"],
])("finds a planted problem in %s", (name, text) => {
  expect(scan(folder(name, text)).problems).toHaveLength(1);
});

it("accepts plain text", () => {
  expect(scan(folder("a.html", "<p>128 patients, 237 eyes</p>")).problems).toEqual([]);
});
