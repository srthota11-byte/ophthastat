// Measures the production build: size, first load, filter speed and layout shift. Usage: npm run measure
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { gzipSync } from "node:zlib";
import { chromium } from "@playwright/test";
import { serve } from "./serve.mjs";

const dist = resolve(import.meta.dirname, "../dist");
const kb = (n) => Math.round(n / 100) / 10;
const median = (values) => [...values].sort((a, b) => a - b)[Math.floor(values.length / 2)];
const site = await serve(dist);
const browser = await chromium.launch();

const DEVICES = {
  desktop: { viewport: { width: 1440, height: 900 }, slowdown: 1, network: null },
  // The settings Lighthouse uses for a mid-range phone on slow 4G.
  phone: { viewport: { width: 390, height: 844 }, slowdown: 4, network: { latency: 150, down: 1638.4 } },
};

async function visit(device, path) {
  const context = await browser.newContext({ viewport: device.viewport, isMobile: device.viewport.width < 700 });
  const page = await context.newPage();
  const client = await context.newCDPSession(page);
  await client.send("Network.enable");
  if (device.network)
    await client.send("Network.emulateNetworkConditions", { offline: false, latency: device.network.latency, downloadThroughput: (device.network.down * 1024) / 8, uploadThroughput: 84375 });
  await client.send("Emulation.setCPUThrottlingRate", { rate: device.slowdown });
  const sent = {};
  const kind = {};
  client.on("Network.responseReceived", (e) => (kind[e.requestId] = e.type));
  client.on("Network.loadingFinished", (e) => (sent[kind[e.requestId]] = (sent[kind[e.requestId]] ?? 0) + e.encodedDataLength));
  await page.addInitScript(() => {
    window.__shift = 0;
    window.__lcp = 0;
    new PerformanceObserver((l) => l.getEntries().forEach((e) => !e.hadRecentInput && (window.__shift += e.value))).observe({ type: "layout-shift", buffered: true });
    new PerformanceObserver((l) => l.getEntries().forEach((e) => (window.__lcp = e.startTime))).observe({ type: "largest-contentful-paint", buffered: true });
  });
  await page.goto(`${site.url}#/${path}`);
  await page.waitForLoadState("networkidle");
  const seen = await page.evaluate(() => ({
    fcp: performance.getEntriesByName("first-contentful-paint")[0]?.startTime ?? null,
    lcp: window.__lcp,
    shift: window.__shift,
  }));
  return { context, page, sent, seen };
}

/** Time from a change of a control to the next painted frame. */
const change = (page, id, value) =>
  page.evaluate(
    ([id, value]) =>
      new Promise((done) => {
        const control = document.getElementById(id);
        Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value").set.call(control, value);
        const start = performance.now();
        control.dispatchEvent(new Event("change", { bubbles: true }));
        requestAnimationFrame(() => setTimeout(() => done(performance.now() - start)));
      }),
    [id, value],
  );

const report = { build: {}, load: {}, interaction: {} };
const files = readdirSync(dist, { recursive: true }).filter((f) => /\.\w+$/.test(f));
for (const file of files.sort()) {
  const content = readFileSync(join(dist, file));
  report.build[file.replace(/-[\w-]{8}\./, ".")] = { kB: kb(content.length), gzip_kB: file.endsWith("woff2") ? kb(content.length) : kb(gzipSync(content).length) };
}
for (const [name, device] of Object.entries(DEVICES)) {
  for (const path of ["", "trials"]) {
    const runs = [];
    for (let i = 0; i < 3; i++) {
      const { context, sent, seen } = await visit(device, path);
      runs.push({ ...seen, sent });
      await context.close();
    }
    const total = Object.values(runs[0].sent).reduce((a, b) => a + b, 0);
    report.load[`${name} /${path}`] = {
      first_paint_ms: Math.round(median(runs.map((r) => r.fcp))),
      largest_paint_ms: Math.round(median(runs.map((r) => r.lcp))),
      layout_shift: Number(median(runs.map((r) => r.shift)).toFixed(3)),
      script_kB: kb(runs[0].sent.Script ?? 0),
      total_kB: kb(total),
    };
  }
  const trials = await visit(device, "trials");
  const filter = [];
  for (const value of ["risk_weak", "none", "", "risk_strong", "severity", ""]) filter.push(await change(trials.page, "f-strategy", value));
  await trials.context.close();
  const forecasting = await visit(device, "forecasting");
  const chart = [];
  for (const value of ["rmse", "crps", "coverage95", "mae"]) chart.push(await change(forecasting.page, "measure", value));
  await forecasting.context.close();
  report.interaction[name] = { filter_ms: { median: Math.round(median(filter)), slowest: Math.round(Math.max(...filter)) }, chart_ms: { median: Math.round(median(chart)), slowest: Math.round(Math.max(...chart)) } };
}
await browser.close();
site.close();
const out = resolve(import.meta.dirname, `../../docs/dashboard/performance${process.env.SITE_URL ? "-live" : ""}.json`);
writeFileSync(out, JSON.stringify(report, null, 1) + "\n");
console.log(JSON.stringify({ load: report.load, interaction: report.interaction }, null, 1));
