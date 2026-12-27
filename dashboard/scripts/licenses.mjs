// Writes public/licenses.txt: the license texts of everything that the built site contains. Usage: npm run licenses
import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";

const root = resolve(import.meta.dirname, "..");
const { packages } = JSON.parse(readFileSync(join(root, "package-lock.json"), "utf8"));
const parts = [];
const without = [];
for (const [path, entry] of Object.entries(packages).sort(([a], [b]) => (a < b ? -1 : 1))) {
  const name = path.split("node_modules/").pop();
  if (!path || entry.dev || entry.devOptional || entry.optional || name.startsWith("@types/")) continue;
  const folder = join(root, path);
  const files = readdirSync(folder).filter((f) => /^(licen[cs]e|copying|unlicense|notice)/i.test(f) && !f.endsWith(".js"));
  const texts = files.map((f) => readFileSync(join(folder, f), "utf8").replaceAll("\r\n", "\n").trim());
  if (existsSync(join(folder, "vendor-licenses"))) texts.push("See vendor-licenses in the package.");
  if (!texts.length) without.push(name);
  const { homepage, repository, author } = JSON.parse(readFileSync(join(folder, "package.json"), "utf8"));
  const from = homepage ?? repository?.url ?? repository ?? "";
  const by = typeof author === "string" ? author.replace(/\s*<[^>]*>/, "") : author?.name;
  const missing = `License: ${entry.license}. The package holds no license file.${by ? ` Author: ${by}.` : ""}`;
  parts.push(`${"=".repeat(78)}\n${name} ${entry.version}\n${from}\n${"=".repeat(78)}\n\n${texts.join("\n\n") || missing}`);
}
const intro = "Software and fonts contained in this website, with their licenses. Made by `npm run licenses`.\n\nThe code of the site itself is under the MIT License, Copyright (c) 2026 Suhas Thota.";
writeFileSync(join(root, "public/licenses.txt"), `${[intro, ...parts].join("\n\n\n")}\n`);
console.log(`licenses: ${parts.length} packages; without a license file: ${without.join(", ") || "none"}`);
