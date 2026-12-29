import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

const PAGES = [
  ["Overview", ""],
  ["Forecasting", "forecasting"],
  ["Retinal biomarker", "biomarker"],
  ["Trial explorer", "trials"],
  ["Robustness", "robustness"],
  ["Methods", "methods"],
  ["Documents", "documents"],
] as const;

const SITE = process.env.SITE_URL ?? "http://127.0.0.1:4173/";

/** Every request must stay on the site, and nothing may fail or log an error. */
function watch(page: Page) {
  const problems: string[] = [];
  page.on("console", (m) => m.type() === "error" && problems.push(m.text()));
  page.on("pageerror", (e) => problems.push(String(e)));
  page.on("request", (r) => ![SITE, "data:", "blob:"].some((start) => r.url().startsWith(start)) && problems.push(`outside: ${r.url()}`));
  page.on("response", (r) => r.status() >= 400 && problems.push(`${r.status()} ${r.url()}`));
  return problems;
}

async function open(page: Page, path: string) {
  await page.goto(`#/${path}`);
  await page.waitForLoadState("networkidle");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await expect(page.getByText(/^Loading the/)).toHaveCount(0);
}

for (const [name, path] of PAGES)
  for (const scheme of ["light", "dark"] as const)
    test(`${name}, ${scheme}: loads, fits the screen, and passes axe`, async ({ page }) => {
      const problems = watch(page);
      await page.emulateMedia({ colorScheme: scheme, reducedMotion: "reduce" });
      await open(page, path);
      const wide = await page.evaluate(() => {
        const room = document.documentElement.clientWidth;
        const inside = (e: Element) => !e.closest(".table-wrap, .hidden, .skip");
        return {
          page: document.documentElement.scrollWidth - room,
          parts: [...document.querySelectorAll("main *")].filter((e) => inside(e) && e.getBoundingClientRect().right > room + 1).map((e) => `${e.tagName}.${e.className}`),
        };
      });
      expect(wide).toEqual({ page: 0, parts: [] });
      // Open what can be opened, so that hidden tables are checked too.
      await page.evaluate(() => document.querySelectorAll<HTMLElement>("main .panel-foot details > summary, main .page > details > summary").forEach((s) => s.click()));
      await page.waitForTimeout(150);
      const { violations } = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"]).analyze();
      expect(violations.map((v) => `${v.id}: ${v.nodes[0]?.target}`)).toEqual([]);
      expect(problems).toEqual([]);
    });

test("the menu leads to every page and moves the focus to its title", async ({ page }) => {
  await open(page, "");
  const menu = page.getByRole("button", { name: "Menu" });
  for (const [name] of [...PAGES.slice(1), PAGES[0]]) {
    if (await menu.isVisible()) await menu.click();
    await page.getByRole("navigation").getByRole("link", { name }).click();
    await expect(page.getByRole("heading", { level: 1 })).toBeFocused();
    await expect(page).toHaveTitle(name === "Overview" ? "OphthaStat" : `${name} | OphthaStat`);
    await expect(page.getByRole("heading", { level: 1 })).toBeInViewport();
  }
});

test("the keyboard reaches the content, the charts and the filters", async ({ page }) => {
  await open(page, "forecasting");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to the content" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.locator("#main")).toBeFocused();
  const chart = page.getByRole("group", { name: /Mean absolute error of each model/ });
  await chart.focus();
  await page.keyboard.press("ArrowDown");
  await expect(chart.locator(".tip")).toContainText("752 patients");
  await page.keyboard.press("Escape");
  await expect(chart.locator(".tip")).toHaveCount(0);
  await page.getByLabel("Measure", { exact: true }).focus();
  await page.keyboard.press("ArrowDown");
  await expect(page.getByRole("group", { name: /Root mean squared error/ })).toBeVisible();
});

test("a chart shows details under the pointer", async ({ page }) => {
  await open(page, "biomarker");
  const row = page.locator(".ic-row").first();
  await row.scrollIntoViewIfNeeded();
  await row.hover();
  await expect(row.locator(".tip")).toContainText("128 patients");
});

test("filters work, and an unsupported combination has no result", async ({ page }) => {
  await open(page, "trials");
  await page.getByLabel("Enrichment strategy").selectOption("risk_weak");
  await page.getByLabel("Share of screened people selected").selectOption("0.25");
  await expect(page.locator("[data-trial]")).toHaveCount(1);
  await expect(page.locator("[data-detail]")).toContainText("2,000");
  await page.reload();
  await expect(page.locator("[data-trial]")).toHaveCount(1);
  await open(page, "trials?noise=1.97&dropout=latent_20");
  await expect(page.getByText("This combination was not simulated.")).toBeVisible();
  await expect(page.locator("[data-detail]")).toHaveCount(0);
});

test("the CSV holds the source values", async ({ page }) => {
  await open(page, "forecasting");
  const waiting = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download CSV of The three decisions in numbers" }).click();
  const file = await waiting;
  expect(file.suggestedFilename()).toBe("protected_decisions.csv");
  const chunks: Buffer[] = [];
  for await (const chunk of await file.createReadStream()) chunks.push(chunk as Buffer);
  expect(Buffer.concat(chunks).toString()).toContain("0.1614413278081768");
});

test("the color choice lasts", async ({ page }) => {
  await open(page, "");
  const menu = page.getByRole("button", { name: "Menu" });
  if (await menu.isVisible()) await menu.click();
  await page.getByLabel("Colors").selectOption("dark");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
});

test("the published documents open, and nothing asks to be indexed", async ({ page, request }) => {
  await open(page, "documents");
  const links = await page.locator("main article a").evaluateAll((all) => all.map((a) => a.getAttribute("href")!));
  const own = links.filter((l) => l.startsWith("./documents/"));
  expect(own.length).toBeGreaterThanOrEqual(5);
  expect(links.filter((l) => !own.includes(l) && !/^https:\/\/github\.com\/srthota11-byte\/ophthastat\/blob\/main\/.+\.md$/.test(l))).toEqual([]);
  for (const link of own) {
    const answer = await request.get(link);
    expect(answer.status(), link).toBe(200);
    expect(answer.headers()["x-robots-tag"]).toContain("noindex");
    expect((await answer.body()).length).toBeGreaterThan(50_000);
  }
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute("content", /noindex/);
  const robots = await (await request.get("robots.txt")).text();
  expect(robots).not.toMatch(/^Disallow: \//m);
});

test("the report opens as a web page under its own strict policy", async ({ page }) => {
  const problems = watch(page);
  await page.goto("documents/docs/FINAL_RESEARCH_REPORT.html");
  await expect(page.getByRole("heading", { level: 1 }).first()).toContainText("Longitudinal Visual Field Modeling");
  expect(problems).toEqual([]);
});

test("the footer names the author and the licenses", async ({ page, request }) => {
  await open(page, "");
  await expect(page.locator("footer")).toContainText("Suhas Thota, an undergraduate student at UC San Diego");
  expect(await (await request.get("licenses.txt")).text()).toContain("SIL OPEN FONT LICENSE");
});
