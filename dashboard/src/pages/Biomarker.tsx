import { useState } from "react";
import { Claim } from "../components/Claim";
import { IntervalChart, Legend, type IntervalRow } from "../components/IntervalChart";
import { Loading, Notice, Page, Section } from "../components/Page";
import { Panel, type PanelTable } from "../components/Panel";
import { Term } from "../components/Term";
import { useData, type Biomarker as Data, type EstimandKey, type Joint } from "../lib/data";
import { count, estimate, num, percent } from "../lib/format";

const UNIT = "dB/year of slower loss per 10 µm thicker baseline RNFL";
const ESTIMANDS: { key: EstimandKey; name: string; compares: string; role: string }[] = [
  { key: "beta_star", name: "Equal true baseline sensitivity", compares: "eyes of equal age, eye pressure and true baseline sensitivity", role: "Primary" },
  { key: "later", name: "Later exams, equal measured baseline", compares: "eyes of equal age, eye pressure and measured first sensitivity, on later exams only", role: "Alternative adjustment" },
  { key: "b3", name: "No baseline adjustment", compares: "eyes of equal age and eye pressure", role: "No adjustment" },
];
const ANALYSIS: Record<string, string> = {
  above_floor: "Only eyes with RNFL above 60 µm",
  with_angle_closure: "Angle-closure eyes included",
  few_unseen: "At most 10% of points unseen at baseline",
  unseen_as_low: "Unseen points counted lower",
  two_exam_baseline: "Baseline from two exams",
};
const CASE: Record<string, string> = {
  level: "Noise grows with damage",
  heavy_tails: "Noise with heavy tails",
  serial: "Noise lasts between visits",
  "one random eye": "One random eye per patient",
};

export function sensitivityRows(data: Data, key: EstimandKey) {
  const main = data.estimates.find((e) => e.analysis === "main" && e.estimand === key)!;
  const wide = data.intervals.find((i) => i.estimand === key && i.interval !== "as reported")!;
  const rows = [
    { group: "As reported", label: "Original analysis", ...main },
    { group: "As reported", label: "Interval widened to reach 95% in synthetic data", ...wide },
    ...data.estimates
      .filter((e) => e.estimand === key && e.analysis !== "main")
      .map((e) => ({ group: "Planned with the analysis", label: ANALYSIS[e.analysis]!, ...e })),
    ...data.checks
      .filter((c) => c.estimand === key && c.check !== "R1")
      .map((c) => ({ group: "Robustness checks", label: CASE[c.case]!, ...c })),
    ...data.scan_error
      .filter((s) => s.estimand === key)
      .map((s) => ({
        group: "Corrected for an assumed error of the scan",
        label: `Scan error of ${num(s.error_sd_um, 1)} µm`,
        estimate: s.corrected,
        low: s.low,
        high: s.high,
      })),
    ...data.checks
      .filter((c) => c.estimand === key && c.check === "R1")
      .map((c) => {
        const slope = c.case.startsWith("shift per");
        const amount = Number(c.case.match(/(-?[\d.]+) dB/)![1]);
        return {
          group: slope
            ? "Unrecorded exams are worse in eyes with thinner RNFL (extension)"
            : "Unrecorded exams are worse than the model expects",
          label: `${num(amount, 2)} dB${slope ? " per 10 µm thinner" : ""}`,
          estimate: c.estimate,
          low: c.low,
          high: c.high,
        };
      }),
  ];
  return rows.map(({ group, label, estimate: value, low, high }) => ({ group, label, estimate: value, low, high }));
}

function boundsTable(name: string, caption: string, first: string, rows: { group: string; label: string; estimate: number; low: number; high: number }[], unit: string, digits: number): PanelTable {
  return {
    name,
    caption,
    columns: [first, "Group", `Estimate (95% interval), ${unit}`, "Interval includes zero"],
    kinds: ["text", "text", "number", "text"],
    rows: rows.map((r) => [r.label, r.group, estimate(r.estimate, r.low, r.high, digits, true), r.low <= 0 && r.high >= 0 ? "Yes" : "No"]),
    raw: { columns: ["group", "row", "estimate", "low", "high"], rows: rows.map((r) => [r.group, r.label, r.estimate, r.low, r.high]) },
  };
}

function Estimates({ data }: { data: Data }) {
  const rows = ESTIMANDS.flatMap(({ key, name }) => {
    const e = data.estimates.find((x) => x.analysis === "main" && x.estimand === key)!;
    const b = data.bayesian.find((x) => x.condition === "main" && x.quantity === key)!;
    return [
      { group: name, label: "Original estimate", estimate: e.estimate, low: e.low, high: e.high, bayes: false },
      { group: name, label: "Bayesian version, same patients", estimate: b.mean, low: b.low, high: b.high, bayes: true },
    ];
  });
  const main = data.estimates.find((e) => e.analysis === "main")!;
  return (
    <Panel
      title="Three ways to ask the question"
      evidence="observational"
      sources={data.sources}
      table={boundsTable("rnfl_estimates", "Confidence intervals for the original estimates, credible intervals for the Bayesian ones", "Version", rows, "dB/year per 10 µm", 3)}
    >
      <Legend
        items={[
          { label: "Original estimate with 95% confidence interval" },
          { label: "Bayesian estimate with 95% credible interval", tone: "third", shape: "square" },
        ]}
      />
      <IntervalChart
        description="Association of baseline RNFL thickness with later loss, for three estimands, each estimated in two ways."
        rows={rows.map(
          (r): IntervalRow => ({
            key: r.group + r.label,
            group: r.group,
            label: r.label,
            estimate: r.estimate,
            low: r.low,
            high: r.high,
            text: estimate(r.estimate, r.low, r.high, 3, true),
            detail: `Compares ${ESTIMANDS.find((e) => e.name === r.group)!.compares}. ${count(main.patients)} patients, ${count(main.eyes)} eyes, ${count(main.exams)} exams.`,
            tone: r.bayes ? "third" : "main",
            shape: r.bayes ? "square" : "circle",
          }),
        )}
        unit={`${UNIT}. Values above zero mean slower loss.`}
        zero
        valueWidth="14rem"
      />
      <ul className="points text">
        <li>
          <strong>The three estimates answer different questions.</strong> They compare eyes with equal true sensitivity,
          with equal measured sensitivity, or with no regard to sensitivity. They should not be averaged.
        </li>
        <li>
          Without the baseline adjustment the interval includes zero. That result is inconclusive. It does not show that
          there is no association.
        </li>
      </ul>
    </Panel>
  );
}

function Sensitivity({ data }: { data: Data }) {
  const [key, setKey] = useState<EstimandKey>("beta_star");
  const rows = sensitivityRows(data, key);
  const { name, compares } = ESTIMANDS.find((e) => e.key === key)!;
  return (
    <Panel
      title="How the estimate holds up"
      evidence="sensitivity"
      sources={data.sources}
      table={boundsTable(`rnfl_sensitivity_${key}`, name, "Analysis", rows, "dB/year per 10 µm", 3)}
    >
      <div className="filters">
        <div className="field">
          <label htmlFor="estimand">Question</label>
          <select id="estimand" value={key} onChange={(e) => setKey(e.target.value as EstimandKey)}>
            {ESTIMANDS.map((e) => (
              <option key={e.key} value={e.key}>
                {e.name}
              </option>
            ))}
          </select>
        </div>
      </div>
      <p className="small soft">Compares {compares}.</p>
      <IntervalChart
        description={`Sensitivity of the RNFL estimate: ${name}.`}
        rows={rows.map(
          (r): IntervalRow => ({
            key: r.group + r.label,
            group: r.group,
            label: r.label,
            estimate: r.estimate,
            low: r.low,
            high: r.high,
            text: estimate(r.estimate, r.low, r.high, 3, true),
            detail: r.low <= 0 && r.high >= 0 ? "The interval includes zero, so this check is inconclusive." : "The interval does not include zero.",
            tone: r.label === "Original analysis" ? "main" : "quiet",
          }),
        )}
        unit={UNIT}
        zero
        valueWidth="14rem"
      />
      <p className="small soft">
        The last group assumes that eyes with thin layers were missing exactly when they were worse. It was added after the
        plan and is not counted as support.
      </p>
    </Panel>
  );
}

const VARIANT: Record<string, string> = {
  reliable: "Few field errors",
  reliable_gve: "Few field errors, one visit shifted by 2 dB",
  unreliable: "More field errors",
  unreliable_gve: "More field errors, one visit shifted by 2 dB",
};
const PAIRS = {
  "C against B": "Scans added to pooled fields (C against B)",
  "B against A": "Pooled fields against a line per eye (B against A)",
  "C against A": "Scans and pooling together (C against A)",
} as const;
type Pair = keyof typeof PAIRS;

function SyntheticGain({ data }: { data: Joint }) {
  const [pair, setPair] = useState<Pair>("C against B");
  const lei = data.lei.filter((r) => r.change === "none" && r.comparison === pair);
  const rows = [
    ...lei
      .filter((r) => !r.variant.startsWith("stable"))
      .map((r) => ({ ...r, group: "LEI-SFD, public synthetic patients", label: VARIANT[r.variant]!, size: `${count(r.people)} synthetic people` })),
    ...lei
      .filter((r) => r.variant.startsWith("stable"))
      .map((r) => ({ ...r, group: "LEI-SFD, files in which nobody changes", label: VARIANT[r.variant.replace("stable_", "")]!, size: `${count(r.people)} synthetic people` })),
    ...data.generated
      .filter((r) => r.comparison === pair)
      .map((r) => ({ ...r, group: "Cohorts generated for this study", label: r.name, size: `${count(r.replicates)} generated cohorts` })),
  ];
  return (
    <Panel
      title="Gain in forecast error 1.5 years ahead"
      evidence="synthetic"
      sources={data.sources}
      table={boundsTable("synthetic_gain", PAIRS[pair], "Scenario", rows.map((r) => ({ ...r, estimate: r.gain })), "dB", 4)}
    >
      <div className="filters">
        <div className="field">
          <label htmlFor="pair">Comparison</label>
          <select id="pair" value={pair} onChange={(e) => setPair(e.target.value as Pair)}>
            {Object.entries(PAIRS).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </div>
      </div>
      {pair === "C against A" && (
        <Notice tone="warn">
          <p>
            <strong>This comparison flatters the scans.</strong> Most of the gain comes from pooling patients, which the
            model without scans does as well.
          </p>
        </Notice>
      )}
      <IntervalChart
        description={`Synthetic data. ${PAIRS[pair]}: gain in mean absolute error with 95% intervals.`}
        rows={rows.map(
          (r): IntervalRow => ({
            key: r.group + r.label,
            group: r.group,
            label: r.label,
            estimate: r.gain,
            low: r.low,
            high: r.high,
            text: `${estimate(r.gain, r.low, r.high, 4, true)} dB`,
            detail: r.size,
            tone: "second",
          }),
        )}
        unit="Gain in mean absolute error, dB. Values to the right of zero favor the first model."
        hollow
        zero
        labelWidth="17rem"
        valueWidth="16.5rem"
      />
      <p className="small soft">
        Intervals of the generated cohorts show simulation error only. For comparison, the plan called a gain of{" "}
        <Claim id="h1_threshold" /> dB practically useful.
      </p>
    </Panel>
  );
}

function Controls({ data }: { data: Joint }) {
  const flagged = data.controls.filter((c) => c.verdict !== "met");
  const show = (c: Joint["controls"][number], v: number) => (c.check.startsWith("false") ? percent(v) : `${num(v, 4)} dB`);
  return (
    <Panel
      title="Checks with no true link between scans and loss"
      evidence="synthetic"
      sources={data.sources}
      table={{
        name: "synthetic_controls",
        caption: "Every check of the scenarios without a link between the rates",
        columns: ["Scenario", "Check", "Result", "Rule", "Verdict"],
        kinds: ["text", "text", "number", "text", "text"],
        rows: data.controls.map((c) => [c.name, c.check, show(c, c.value), c.rule, c.verdict === "met" ? "Met" : "Flagged"]),
        raw: { columns: Object.keys(data.controls[0]!), rows: data.controls.map((c) => Object.values(c)) },
      }}
    >
      <ul className="points text">
        <li>
          <Claim id="j_controls" /> checks without any shared information were met. Scans gave no gain there, as they
          should.
        </li>
        <li>
          <strong>{count(flagged.length)} checks with shared noise were flagged.</strong> If the noise of scan and field is
          shared and lasts between visits, the joint model reports a link that does not exist in{" "}
          <Claim id="j_false_lasting" /> of cohorts.
        </li>
        <li>
          When a link was built in, the model recovered it. <Claim id="j_met" /> recovery checks were met, and{" "}
          <Claim id="j_flagged" /> were flagged.
        </li>
      </ul>
    </Panel>
  );
}

export default function Biomarker() {
  const data = useData("biomarker");
  const joint = useData("joint");
  return (
    <Page
      name="Retinal biomarker"
      title="Does a thicker nerve fiber layer go with slower loss?"
      lead={
        <>
          <p>
            In the GRAPE dataset, <Claim id="e1_patients" /> patients with open-angle glaucoma had one scan of the{" "}
            retinal nerve fiber layer (<Term is="rnfl" />) at baseline and visual fields afterwards. Thicker layers
            went with slower loss, but how clearly depends on the question.
          </p>
          <p className="small soft">
            This is an association in one small cohort. It does not show a cause, and RNFL is not presented as a validated
            biomarker.
          </p>
        </>
      }
    >
      <Section title="Real patients">
        {data.data ? (
          <>
            <Estimates data={data.data} />
            <Sensitivity data={data.data} />
          </>
        ) : (
          <Loading failed={data.failed} what="RNFL results" />
        )}
      </Section>

      <Section title="What limits this result">
        <ul className="points text">
          <li>
            <strong>One scan per eye.</strong> GRAPE holds a single RNFL measurement per eye, so its error cannot be
            estimated. The corrections above assume an error. They do not measure one.
          </li>
          <li>
            <strong>One eye per patient.</strong> With one random eye from each person the estimate is{" "}
            <Claim id="g_one_eye" />, and the interval includes zero.
          </li>
          <li>
            <strong>An unstable covariance.</strong> <Claim id="singular_star" /> of the bootstrap refits for the primary
            estimate had a covariance at the edge of what is possible, and <Claim id="singular_later" /> for the later-exam
            estimate. The plan calls any estimate above 5% unstable.
          </li>
          <li>
            <strong>Intervals that were too narrow.</strong> In synthetic data the 95% interval of the primary estimate
            covered the truth in <Claim id="cover_star" /> of data sets. The widened interval is shown above.
          </li>
          <li>
            <strong>A short follow-up.</strong> The median is <Claim id="e1_followup" /> years, and{" "}
            <Claim id="missing_eyes" /> open-angle eyes had no scan.
          </li>
        </ul>
      </Section>

      <Section
        divide
        id="synthetic"
        title="Synthetic patients: do repeated scans improve forecasts?"
        intro={
          <>
            <p>
              No public dataset in this study has repeated scans and fields in real patients. This part therefore uses
              computer-made patients, with a known truth. <strong>It is not evidence about scans in real patients</strong>,
              and it was never combined with the results above.
            </p>
            <p>
              Model A draws a line for each eye. Model B pools the fields of all patients. Model C adds scans to model B.
              Only C against B shows what scans add.
            </p>
          </>
        }
      >
        {joint.data ? (
          <>
            <SyntheticGain data={joint.data} />
            <Controls data={joint.data} />
          </>
        ) : (
          <Loading failed={joint.failed} what="synthetic results" />
        )}
      </Section>
    </Page>
  );
}
