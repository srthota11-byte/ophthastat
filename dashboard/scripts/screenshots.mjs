// Pictures of the built site for docs/dashboard/screenshots. Usage: npm run screenshots [folder] [scale]
import { mkdirSync } from "node:fs";
import { join, resolve } from "node:path";
import { chromium } from "@playwright/test";
import { serve } from "./serve.mjs";

const out = resolve(process.argv[2] ?? join(import.meta.dirname, "../../docs/dashboard/screenshots"));
const scale = Number(process.argv[3] ?? 2);
const full = process.argv[4] === "full";
const PAGES = { overview: "", forecasting: "forecasting", biomarker: "biomarker", trials: "trials", robustness: "robustness", methods: "methods", documents: "documents" };
const SHOTS = [
  { name: "desktop", width: 1440, height: 900, theme: "light", pages: Object.keys(PAGES) },
  { name: "phone", width: 390, height: 844, theme: "light", pages: Object.keys(PAGES) },
  { name: "desktop-dark", width: 1440, height: 900, theme: "dark", pages: ["overview", "trials"] },
];

mkdirSync(out, { recursive: true });
const site = await serve(resolve(import.meta.dirname, "../dist"));
const browser = await chromium.launch();
await Promise.all(
  SHOTS.map(async ({ name, width, height, theme, pages }) => {
    const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: scale, colorScheme: theme, reducedMotion: "reduce" });
    for (const page of pages) {
      const tab = await context.newPage();
      await tab.goto(`${site.url}#/${PAGES[page]}`);
      await tab.waitForLoadState("networkidle");
      await tab.evaluate(() => document.fonts.ready);
      await tab.screenshot({ path: join(out, `${page}-${name}.png`), fullPage: full });
      await tab.close();
    }
  }),
);
await browser.close();
site.close();
