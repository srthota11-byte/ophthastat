import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

/** Tests read the committed data files, not made-up ones. */
vi.stubGlobal("fetch", async (url: string) => {
  const name = String(url).split("/data/")[1]!;
  try {
    const text = readFileSync(resolve(import.meta.dirname, "../public/data", name), "utf8");
    return { ok: true, status: 200, json: async () => JSON.parse(text) };
  } catch {
    return { ok: false, status: 404, json: async () => null };
  }
});
vi.stubGlobal(
  "ResizeObserver",
  class {
    observe() {}
    disconnect() {}
  },
);
window.scrollTo = () => {};

afterEach(() => {
  cleanup();
  window.location.hash = "";
});
