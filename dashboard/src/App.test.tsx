import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import App, { PAGES } from "./App";
import { documentUrl } from "./config";
import type { Confirmatory, Documents, Robustness } from "./lib/data";
import { filterConclusions } from "./pages/Robustness";

const read = (name: string) => JSON.parse(readFileSync(resolve(import.meta.dirname, "../public/data", name), "utf8"));
const conclusions = (read("robustness.json") as Robustness).conclusions;

async function open(address: string) {
  window.location.hash = address;
  const user = userEvent.setup();
  const view = render(<App />);
  await screen.findByRole("heading", { level: 1 }, { timeout: 5000 });
  await waitFor(() => expect(view.container.textContent).not.toMatch(/Loading the/), { timeout: 5000 });
  return { user, ...view };
}

describe("every page", () => {
  it.each(PAGES.map((p) => [p.path]))("%s opens with one title and an evidence notice", async (path) => {
    const { container } = await open(path);
    expect(screen.getAllByRole("heading", { level: 1 })).toHaveLength(1);
    expect(container.textContent).toMatch(/For research only/);
    expect(container.textContent).not.toMatch(/undefined|NaN|\[object/);
  });
  it("says so when an address does not exist", async () => {
    await open("/nothing");
    expect(screen.getByRole("heading", { level: 1 }).textContent).toMatch(/no page/);
  });
});

describe("the protected decisions", () => {
  it("match the released result, with units and intervals", async () => {
    const { container } = await open("/");
    const texts = ["0.161 (0.073 to 0.260) dB", "0.875 (0.694 to 1.065) dB", "0.008 (−0.024 to 0.047) dB", "0.045 (0.002 to 0.107)"];
    const shown = [...container.querySelectorAll(".gauge strong")].map((e) => e.textContent);
    expect(shown).toEqual(texts);
    for (const h of (read("confirmatory.json") as Confirmatory).hypotheses) {
      const card = container.querySelector(`[data-hypothesis=${h.hypothesis}]`)!;
      expect(card.textContent).toContain(h.conclusion_text);
    }
    expect(container.querySelector("[data-hypothesis=H1]")!.textContent).toContain("0.0027");
    expect(container.querySelector("[data-hypothesis=H2]")!.textContent).toContain("0.6636");
    expect(container.querySelector("[data-hypothesis=H3]")!.textContent).toContain("0.0814");
  });
  it("call M0 the mean of earlier exams", async () => {
    const { container } = await open("/forecasting");
    expect(container.textContent).toContain("mean of the eye's earlier exams (M0)");
    expect(container.textContent).not.toMatch(/last value|most recent (value|exam)/i);
  });
});

describe("evidence labels", () => {
  it("keep synthetic results in a section of their own", async () => {
    const { container } = await open("/biomarker");
    const synthetic = container.querySelector("#synthetic")!;
    expect(synthetic.querySelectorAll("[data-evidence=synthetic]").length).toBeGreaterThan(1);
    expect(synthetic.querySelectorAll("[data-real=true]")).toHaveLength(0);
    synthetic.remove();
    expect(container.querySelectorAll("[data-evidence=synthetic]")).toHaveLength(0);
  });
  it("call every trial hypothetical", async () => {
    const { container } = await open("/trials");
    for (const panel of container.querySelectorAll(".panel"))
      expect(panel.querySelector("[data-evidence=simulated]"), panel.textContent!.slice(0, 40)).not.toBeNull();
  });
});

describe("trial explorer", () => {
  it("filters, and keeps the choice in the address", async () => {
    const { user, container } = await open("/trials");
    const before = container.querySelectorAll("[data-trial]").length;
    await user.selectOptions(screen.getByLabelText("Enrichment strategy"), "risk_weak");
    expect(container.querySelectorAll("[data-trial]").length).toBeLessThan(before);
    expect(window.location.hash).toContain("strategy=risk_weak");
  });
  it("disables choices that were not simulated", async () => {
    await open("/trials");
    const disabled = within(screen.getByLabelText("Measurement variability")).getAllByRole("option").filter((o) => (o as HTMLOptionElement).disabled);
    expect(disabled.length).toBeGreaterThan(0);
  });
  it("shows no result for an unsupported combination, and offers a way back", async () => {
    const { user, container } = await open("/trials?effect=slowing_40&study=6b");
    expect(container.textContent).toContain("This combination was not simulated");
    expect(container.querySelector("[data-detail]")).toBeNull();
    await user.click(screen.getAllByRole("button", { name: "Back to the base case" })[0]!);
    expect(container.querySelector("[data-detail]")).not.toBeNull();
  });
  it("warns about inflated false positives and withholds power", async () => {
    const { container } = await open("/trials?dropout=latent_10_30&strategy=none&estimator=mixed");
    const detail = container.querySelector("[data-detail]")!;
    expect(detail.textContent).toContain("does not keep its false-positive rate");
    expect(detail.textContent).toContain("Not valid power, withheld");
    expect(detail.textContent).toContain("Withheld");
    expect(detail.querySelector("svg[height='280']")).toBeNull();
  });
  it("labels the superseded screening count", async () => {
    const { container } = await open("/trials");
    const panel = [...container.querySelectorAll(".panel")].find((p) => p.textContent!.includes("Correction: the screening count"))!;
    expect(panel.textContent).toMatch(/superseded/);
  });
});

describe("robustness register", () => {
  it("shows all conclusions with the right counts", async () => {
    const { container, user } = await open("/robustness");
    expect(container.querySelectorAll("[data-conclusion]")).toHaveLength(24);
    for (const [name, n] of [["Robust 7", 7], ["Sensitive 10", 10], ["Reversed 5", 5], ["Unresolved 2", 2]] as const) {
      await user.click(screen.getByRole("button", { name }));
      expect(container.querySelectorAll("[data-conclusion]")).toHaveLength(n);
    }
  });
  it("searches the text and filters by evidence and phase", () => {
    expect(filterConclusions(conclusions, "dropout", "", "", "").length).toBeGreaterThan(0);
    expect(filterConclusions(conclusions, "dropout zebra", "", "", "")).toEqual([]);
    expect(filterConclusions(conclusions, "", "", "observational", "").every((c) => c.phases.includes("4A"))).toBe(true);
    expect(filterConclusions(conclusions, "", "", "", "C1")).toHaveLength(4);
  });
  it("says that a reversed finding does not change a decision", async () => {
    const { container } = await open("/robustness");
    expect(container.textContent).toContain("A reversed conclusion does not change a protected decision");
  });
});

describe("reproduction", () => {
  it("reports what failed, and does not claim more", async () => {
    const { container } = await open("/methods");
    expect(container.textContent).toContain("37 of 362,781 values fell outside");
    expect(container.textContent).toContain("has not been independently reproduced");
    expect(container.textContent).toContain("Hosted checks have not passed since Phase 5");
    expect(container.textContent).toContain("Untested");
  });
});

describe("documents", () => {
  const index = (read("documents.json") as Documents).documents;
  it("are all listed, without links while the study is private", async () => {
    vi.stubEnv("VITE_DOCUMENT_LINKS", "");
    const { container } = await open("/documents");
    for (const d of index) expect(container.textContent).toContain(d.title);
    expect(container.querySelectorAll("main article a")).toHaveLength(0);
    expect(container.textContent).toContain("not public yet");
    vi.unstubAllEnvs();
  });
  it("get links only in a mode that allows them", () => {
    expect(documentUrl("docs/A.md", undefined, undefined)).toBeNull();
    expect(documentUrl("docs/A.md", "off", "https://example.org")).toBeNull();
    expect(documentUrl("docs/A.md", "released", undefined)).toBeNull();
    expect(documentUrl("docs/A.md", "released", "http://example.org")).toBeNull();
    expect(documentUrl("docs/A.md", "released", "https://example.org/x/")).toBe("https://example.org/x/docs/A.md");
    expect(documentUrl("docs/A.md", "local")).toBe("/documents/docs/A.md");
  });
});

it("opens the numbers of a chart as a table", async () => {
  const { user } = await open("/forecasting");
  const panel = screen.getByRole("region", { name: "The three decisions in numbers" });
  await user.click(within(panel).getByText("Show as a table"));
  const table = await within(panel).findByRole("table");
  expect(within(table).getAllByRole("row")).toHaveLength(5);
  expect(table.textContent).toContain("0.1614 (0.0727 to 0.2601)");
});
