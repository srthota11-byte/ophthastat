// Searches dist/ for things that must never be on a website: keys, local paths, names, patient-level fields.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, resolve } from "node:path";

const RULES = {
  "secret key": /\b(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[\w-]{10,})\b|-----BEGIN [A-Z ]*PRIVATE KEY-----/,
  "key or password setting": /["']?(api[_-]?key|secret|password|access[_-]?token)["']?\s*[:=]\s*["'][^"']{6,}["']/i,
  "email address": /[\w.+-]+@[\w-]+\.(com|org|net|edu|io|dev)\b/i,
  "local path": /(\/home\/\w+|\/Users\/\w+|\/mnt\/\w+|[A-Z]:\\\\?Users)/,
  "patient-level field": /["'](patient|eye|person|subject|record|visit)_?(id|key|number)["']/i,
  "patient-level file": /(data\/(raw|interim|processed|protected|private)|artifacts\/|\.parquet|\.rds)\b/i,
};
const ENDINGS = new Set(["html", "js", "css", "json", "svg", "woff2", "txt", "pdf"]);

export function scan(folder) {
  const problems = [];
  const files = readdirSync(folder, { recursive: true }).map((f) => join(folder, f)).filter((f) => statSync(f).isFile());
  for (const file of files) {
    const name = relative(folder, file);
    const ending = name.split(".").pop();
    if (!ENDINGS.has(ending)) problems.push(`${name}: unexpected kind of file`);
    if (ending === "woff2" || ending === "pdf") continue;
    const text = readFileSync(file, "utf8");
    for (const [what, pattern] of Object.entries(RULES)) {
      const found = text.match(pattern);
      // License texts are quoted in full, with the addresses their authors put there.
      if (what === "email address" && name === "licenses.txt") continue;
      if (found) problems.push(`${name}: ${what}: ${found[0].slice(0, 60)}`);
    }
  }
  return { files: files.length, problems };
}

if (process.argv[1] === import.meta.filename) {
  const { files, problems } = scan(resolve(import.meta.dirname, "../dist"));
  console.log(problems.length ? problems.join("\n") : `scan: ${files} files, nothing found`);
  process.exitCode = problems.length ? 1 : 0;
}
