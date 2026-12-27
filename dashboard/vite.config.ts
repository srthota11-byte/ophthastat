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

/** The preview sends the headers that the prepared host would send, so the browser tests run under them. */
const hosting = JSON.parse(readFileSync(resolve(import.meta.dirname, "vercel.json"), "utf8")) as {
  headers: { source: string; headers: { key: string; value: string }[] }[];
};
const headers = Object.fromEntries(hosting.headers[0]!.headers.map((h) => [h.key, h.value]));

export default defineConfig({
  base: "./", // works in any folder of any static host
  plugins: [react(), localDocuments()],
  server: { host: "127.0.0.1", port: 5173 },
  preview: { host: "127.0.0.1", port: 4173, headers },
  build: { target: "es2022", sourcemap: false },
  test: {
    environment: "jsdom",
    include: ["src/**/*.test.{ts,tsx}", "scripts/*.test.mjs"],
    setupFiles: ["src/test-setup.ts"],
  },
});
