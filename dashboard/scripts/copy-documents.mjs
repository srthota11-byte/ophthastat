// Copies the PDF and HTML files of the document index into dist/documents/ and checks each against its checksum.
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";

const here = import.meta.dirname;
const { documents } = JSON.parse(readFileSync(resolve(here, "../public/data/documents.json"), "utf8"));
const files = documents.flatMap((d) => d.files).filter((f) => /\.(pdf|html)$/.test(f.path));
for (const { path, sha256 } of files) {
  const content = readFileSync(resolve(here, "../..", path));
  if (createHash("sha256").update(content).digest("hex") !== sha256) throw new Error(`${path} differs from the document index`);
  const target = join(here, "../dist/documents", path);
  mkdirSync(dirname(target), { recursive: true });
  writeFileSync(target, content);
}
console.log(`documents: ${files.length} copied`);
