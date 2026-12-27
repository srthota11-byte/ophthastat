import { useDeferredValue, useMemo, useState } from "react";
import { Claim } from "../components/Claim";
import { DataTable } from "../components/DataTable";
import { DocumentLink } from "../components/DocumentLink";
import { Evidence } from "../components/Evidence";
import { Loading, Notice, Page, Section } from "../components/Page";
import { download, toCsv } from "../lib/csv";
import { useData, type Classification, type Conclusion } from "../lib/data";
import { EVIDENCE, type EvidenceType } from "../lib/evidence";
import { count } from "../lib/format";

export const CLASSES: Record<Classification, { label: string; meaning: string }> = {
  robust: { label: "Robust", meaning: "Held in every relevant check" },
  sensitive: { label: "Sensitive", meaning: "Same direction, but the size or certainty changed" },
  reversed: { label: "Reversed", meaning: "Turned around in at least one relevant check" },
  unresolved: { label: "Unresolved", meaning: "The evidence could not decide" },
};

function Mark({ of }: { of: Classification }) {
  const line = { stroke: "currentColor", strokeWidth: 2, fill: "none" };
  return (
    <span className="mark">
      <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
        {of === "robust" && <path d="M2 8.5l4 4 8-9" {...line} />}
        {of === "sensitive" && <path d="M1.5 9.5c2-5 4.5-5 6.5-1.5s4.5 3.5 6.5-1.5" {...line} />}
        {of === "reversed" && <path d="M2 5h11M10 2l3 3-3 3M14 11H3M6 8.500l-3 2.500 3 3" {...line} />}
        {of === "unresolved" && <path d="M5 5.500a3 3 0 1 1 4 2.800c-.8.400-1 1-1 1.700M8 12.500v1.500" {...line} />}
      </svg>
      {CLASSES[of].label}
    </span>
  );
}

const FOLD = (text: string) => text.toLowerCase().replaceAll("−", "-");

export function filterConclusions(all: Conclusion[], search: string, kind: string, evidence: string, phase: string) {
  const words = FOLD(search).split(/\s+/).filter(Boolean);
  return all.filter((c) => {
    const text = FOLD([c.id, c.text, c.original, c.reading, c.limits, c.assumptions.join(" "), c.classification].join(" "));
    return (
      words.every((word) => text.includes(word)) &&
      (!kind || c.classification === kind) &&
      (!evidence || c.evidence === evidence) &&
      (!phase || c.phases.includes(phase))
    );
  });
}

const CHECKS: Record<string, string> = {
  R1: "R1, unrecorded exams",
  R2: "R2, joint model of leaving",
  R3: "R3, timing of visits",
  R4: "R4, noise models",
  R5: "R5, cohort rules",
  R6: "R6, one eye per patient",
  main: "Main analysis",
};

function EvidenceRows({ id }: { id: string }) {
  const { data, failed } = useData("robustness_evidence");
  if (!data) return <Loading failed={failed} what="checks" />;
  const rows = data.rows[id] ?? [];
  const at = (name: string) => data.columns.indexOf(name);
  const show = (v: unknown) => (typeof v === "number" ? v.toLocaleString("en-US", { maximumSignificantDigits: 3 }).replace("-", "−") : "");
  const status: Record<string, string> = { sap: "Planned", extension: "Added later" };
  return (
    <div className="stack">
      <DataTable
        caption={`${count(rows.length)} checks. Units differ between checks, and ratios are compared with 1.`}
        columns={["Scenario", "Check", "Estimate", "Low", "High", "Counted", "Planned"]}
        kinds={["text", "text", "number", "number", "number", "text", "text"]}
        rows={rows.map((r) => [
          String(r[at("scenario")]),
          CHECKS[String(r[at("check")])] ?? String(r[at("check")]),
          show(r[at("estimate")]),
          show(r[at("low")]),
          show(r[at("high")]),
          r[at("counts")] ? "Yes" : `No${r[at("note")] ? `: ${r[at("note")]}` : ""}`,
          status[String(r[at("status")])] ?? String(r[at("status")] ?? ""),
        ])}
      />
      <p>
        <button type="button" className="link-button" onClick={() => download(`checks_${id}.csv`, toCsv(data.columns, rows))}>
          Download these checks as CSV
        </button>
      </p>
    </div>
  );
}

function Entry({ c }: { c: Conclusion }) {
  const [open, setOpen] = useState(false);
  const [checks, setChecks] = useState(false);
  return (
    <details className="conclusion" data-conclusion={c.id} onToggle={(e) => e.target === e.currentTarget && setOpen(e.currentTarget.open)}>
      <summary>
        <h3>{c.text}</h3>
        <span className="meta">
          <Mark of={c.classification} />
          <Evidence type={c.evidence} />
          <span>{c.id}</span>
        </span>
      </summary>
      {open && (
        <div className="conclusion-body">
          {c.confirmatory && (
            <Notice>
              <p>
                The protected decision on this question stands. The checks here use development patients and do not change
                it.
              </p>
            </Notice>
          )}
          <dl className="facts">
            <div>
              <dt>Original result</dt>
              <dd>{c.original}</dd>
            </div>
            <div>
              <dt>What the checks showed</dt>
              <dd>{c.reading}</dd>
            </div>
            <div>
              <dt>Why it is called {CLASSES[c.classification].label.toLowerCase()}</dt>
              <dd>
                By the fixed rule: {c.reason}. {count(c.scenarios)} checks counted, {count(c.planned)} of them planned in
                advance
                {c.not_counted ? `, and ${count(c.not_counted)} more shown but not counted` : ""}.
              </dd>
            </div>
            <div>
              <dt>Assumptions it rests on</dt>
              <dd>{c.assumptions.join("; ")}</dd>
            </div>
            <div>
              <dt>Limits</dt>
              <dd>{c.limits}</dd>
            </div>
            <div>
              <dt>Evidence</dt>
              <dd>{c.kind}</dd>
            </div>
            <div>
              <dt>Reports</dt>
              <dd>
                {c.reports.map((id, i) => (
                  <span key={id}>
                    {i > 0 && ", "}
                    <DocumentLink id={id}>{id.includes("confirmatory") ? "Protected result" : id.replace("docs/PHASE_", "Phase ").replace("_REPORT", "")}</DocumentLink>
                  </span>
                ))}
              </dd>
            </div>
          </dl>
          <details onToggle={(e) => setChecks(e.currentTarget.open)}>
            <summary>Every check of this conclusion</summary>
            {checks && <EvidenceRows id={c.id} />}
          </details>
        </div>
      )}
    </details>
  );
}

function Register({ all }: { all: Conclusion[] }) {
  const [search, setSearch] = useState("");
  const [kind, setKind] = useState("");
  const [evidence, setEvidence] = useState("");
  const [phase, setPhase] = useState("");
  const text = useDeferredValue(search);
  const found = useMemo(() => filterConclusions(all, text, kind, evidence, phase), [all, text, kind, evidence, phase]);
  const phases = [...new Set(all.flatMap((c) => c.phases))].sort();
  const kinds = [...new Set(all.map((c) => c.evidence))];
  const clear = () => [setSearch, setKind, setEvidence, setPhase].forEach((set) => set(""));
  return (
    <>
      <div className="row" role="group" aria-label="Show conclusions that are">
        <button type="button" className="button" aria-pressed={!kind} onClick={() => setKind("")}>
          All {count(all.length)}
        </button>
        {Object.entries(CLASSES).map(([key, { label }]) => (
          <button key={key} type="button" className="button" aria-pressed={kind === key} onClick={() => setKind(kind === key ? "" : key)}>
            {label} {count(all.filter((c) => c.classification === key).length)}
          </button>
        ))}
      </div>
      <dl className="facts">
        {Object.entries(CLASSES).map(([key, { label, meaning }]) => (
          <div key={key}>
            <dt>
              <Mark of={key as Classification} />
              <span className="hidden">{label}</span>
            </dt>
            <dd>{meaning}</dd>
          </div>
        ))}
      </dl>
      <div className="filters">
        <div className="field">
          <label htmlFor="search">Search</label>
          <input id="search" type="search" value={search} placeholder="For example dropout or slope" onChange={(e) => setSearch(e.target.value)} />
        </div>
        <div className="field">
          <label htmlFor="evidence">Evidence</label>
          <select id="evidence" value={evidence} onChange={(e) => setEvidence(e.target.value)}>
            <option value="">Any</option>
            {kinds.map((k) => (
              <option key={k} value={k}>
                {EVIDENCE[k as EvidenceType].label}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="phase">Phase of the study</label>
          <select id="phase" value={phase} onChange={(e) => setPhase(e.target.value)}>
            <option value="">Any</option>
            {phases.map((p) => (
              <option key={p} value={p}>
                {p === "C1" ? "Protected test" : `Phase ${p}`}
              </option>
            ))}
          </select>
        </div>
      </div>
      <p role="status">
        {count(found.length)} of {count(all.length)} conclusions
      </p>
      {found.length ? (
        <div className="stack">
          {found.map((c) => (
            <Entry key={c.id} c={c} />
          ))}
        </div>
      ) : (
        <Notice>
          <div className="stack">
            <p>
              <strong>No conclusion matches.</strong> Try a shorter search or fewer filters.
            </p>
            <p>
              <button type="button" className="button" onClick={clear}>
                Clear search and filters
              </button>
            </p>
          </div>
        </Notice>
      )}
    </>
  );
}

export default function Robustness() {
  const { data, failed } = useData("robustness");
  return (
    <Page
      name="Robustness"
      title="Which conclusions hold up?"
      lead={
        <>
          <p>
            <Claim id="n_conclusions" /> conclusions were tested again under other assumptions about missing exams, noise,
            eligibility and trial design. The rules for each label were fixed before the checks ran.
          </p>
          <Notice>
            <p>
              <strong>A reversed conclusion does not change a protected decision.</strong> H1, H2 and H3 were decided once,
              on patients set aside. The checks use development patients, a second dataset and simulations. They show what a
              finding depends on.
            </p>
          </Notice>
        </>
      }
    >
      <Section title="Register of conclusions">
        {data ? <Register all={data.conclusions} /> : <Loading failed={failed} what="register" />}
      </Section>
    </Page>
  );
}
