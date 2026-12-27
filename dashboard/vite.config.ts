/// <reference types="vitest/config" />
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import react from "@vitejs/plugin-react";
import { defineConfig, type Plugin } from "vite";

const TYPES: Record<string, string> = {
  pdf: "application/pdf",
  html: "text/html; charset=utf-8",
  md: "text/plain; charset=utf-8",
};

/** `npm run dev` only: serve the documents of the index from the repository, on this computer. */
function localDocuments(): Plugin {
  return {
    name: "local-documents",
    apply: "serve",
    configureServer(server) {
      const index = JSON.parse(readFileSync(resolve(import.meta.dirname, "public/data/documents.json"), "utf8")) as {
        documents: { files: { path: string }[] }[];
      };
      const listed = new Set(index.documents.flatMap((d) => d.files.map((f) => f.path)));
      server.middlewares.use("/documents/", (request, response) => {
        const path = decodeURIComponent((request.url ?? "").split("?")[0]!.replace(/^\//, ""));
        if (!listed.has(path)) {
          response.statusCode = 404;
          return response.end("Not in the index of documents.");
        }
        response.setHeader("Content-Type", TYPES[path.split(".").pop()!] ?? "text/plain");
        response.end(readFileSync(resolve(import.meta.dirname, "..", path)));
      });
    },
  };
}

/** The preview sends the headers of vercel.json, so the browser tests run under the settings of the host. */
function hostingHeaders(): Plugin {
  const hosting = JSON.parse(readFileSync(resolve(import.meta.dirname, "vercel.json"), "utf8")) as {
    headers: { source: string; headers: { key: string; value: string }[] }[];
  };
  const rules = hosting.headers.map((rule) => ({ ...rule, matches: new RegExp(`^${rule.source}$`) }));
  return {
    name: "hosting-headers",
    configurePreviewServer(server) {
      server.middlewares.use((request, response, next) => {
        const path = (request.url ?? "/").split("?")[0]!;
        for (const rule of rules) if (rule.matches.test(path)) for (const h of rule.headers) response.setHeader(h.key, h.value);
        next();
      });
    },
  };
}

export default defineConfig({
  base: "./", // works in any folder of any static host
  plugins: [react(), localDocuments(), hostingHeaders()],
  server: { host: "127.0.0.1", port: 5173 },
  preview: { host: "127.0.0.1", port: 4173 },
  build: { target: "es2022", sourcemap: false },
  test: {
    environment: "jsdom",
    include: ["src/**/*.test.{ts,tsx}", "scripts/*.test.mjs"],
    setupFiles: ["src/test-setup.ts"],
  },
});
