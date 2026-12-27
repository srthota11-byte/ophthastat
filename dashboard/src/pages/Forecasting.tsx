import { useState } from "react";
import { Claim } from "../components/Claim";
import { COMPARATOR, DecisionBoard, shown } from "../components/DecisionBoard";
import { IntervalChart, type IntervalRow } from "../components/IntervalChart";
import { Loading, Notice, Page, Section } from "../components/Page";
import { Panel } from "../components/Panel";
import { Term } from "../components/Term";
import { useData, type Confirmatory, type Forecasting as Data, type Performance } from "../lib/data";
import { count, estimate, num, percent, pValue } from "../lib/format";

const MODEL: Record<string, string> = {
  M0: "Mean of the eye's earlier exams",
  M1: "A separate line for each eye",
  M2: "One slope for all, own level",
  M3: "Mixed model",
  M4: "Mixed model, skewed slopes",
  M7: "Mixed model, curved time",
};
const TASKS = [
  { key: "min3", label: "Eyes with at least 3 earlier exams" },
  { key: "min4", label: "Eyes with at least 4 earlier exams" },
  { key: "min5", label: "Eyes with at least 5 earlier exams" },
  { key: "min5_last5", label: "Same eyes, only their last 5 exams used" },
  { key: "min5_last4", label: "Same eyes, only their last 4 exams used" },
  { key: "min5_last3", label: "Same eyes, only their last 3 exams used" },
];
const MEASURES = {
  mae: { label: "Mean absolute error", unit: "Mean absolute error in dB. Smaller is better.", digits: 2 },
  rmse: { label: "Root mean squared error", unit: "Root mean squared error in dB. Smaller is better.", digits: 2 },
  crps: { label: "CRPS", unit: "CRPS in dB. Smaller is better.", digits: 2 },
  coverage95: { label: "Coverage of 95% intervals", unit: "Share of measured values inside the 95% interval. Closer to 95% is better.", digits: 1 },
} as const;
type Measure = keyof typeof MEASURES;

export function measureText(row: Performance, measure: Measure): string {
  const [value, low, high] = [row[measure], row[`${measure}_low`], row[`${measure}_high`]];
  return measure === "coverage95"
    ? `${percent(value)} (${percent(low)} to ${percent(high)})`
    : estimate(value, low, high, MEASURES[measure].digits);
}

function name(row: Performance) {
  return `${MODEL[row.model]}${row.use === "both_eyes" ? ", both eyes used" : ""}`;
}

function ProtectedNumbers({ data }: { data: Confirmatory }) {
  const lines = data.hypotheses.flatMap((h) => h.comparisons.map((c) => ({ h, c, s: shown(h.hypothesis, c) })));
  return (
    <Panel
      title="The three decisions in numbers"
      evidence="protected"
      sources={data.sources}
      table={{
        name: "protected_decisions",
        caption: "One run on patients set aside. Holm-adjusted p-values decide.",
        columns: ["Hypothesis", "Compared with", "Estimate (95% interval)", "Unit", "p", "Holm p", "Useful size", "Decision"],
        kinds: ["text", "text", "number", "text", "number", "number", "number", "text"],
        rows: lines.map(({ h, c, s }) => [
          h.hypothesis,
          COMPARATOR[c.comparator],
          estimate(s.value, s.low, s.high, 4),
          data.units[h.hypothesis],
          pValue(c.p),
          pValue(h.p_holm),
          num(h.threshold, 2),
          h.conclusion_text,
        ]),
        raw: {
          columns: ["hypothesis", "comparator", "patients", "estimate", "low", "high", "unit", "p", "p_holm", "useful_size", "decision"],
          rows: lines.map(({ h, c, s }) => [
            h.hypothesis, c.comparator, c.patients, s.value, s.low, s.high, data.units[h.hypothesis], c.p, h.p_holm, h.threshold, h.conclusion_text,
          ]),
        },
      }}
    >
      <ul className="points text">
        <li>
          <strong>H1 is supported, and its practical size is uncertain.</strong> The mixed model beat the mean of earlier
          exams by <Claim id="h1_m0" /> dB and a separate line per eye by <Claim id="h1_m1" /> dB. The useful size was{" "}
          <Claim id="h1_threshold" /> dB, and the first interval includes smaller gains.
        </li>
        <li>
          <strong>H2 was not shown.</strong> Skewed slopes changed the CRPS by <Claim id="h2_gain" /> dB. That average
          rests on one patient: without that patient it is not above zero.
        </li>
        <li>
          <strong>H3 was not shown.</strong> The R² was <Claim id="h3_r2" />, with a Holm-adjusted p of{" "}
          <Claim id="h3_holm" />. The unadjusted p of <Claim id="h3_p" /> is not the basis of the decision.
        </li>
        <li>
          The intervals resample test patients and hold the models fixed. Power was limited, so “not shown” is not evidence
          that nothing is there.
        </li>
      </ul>
    </Panel>
  );
}

function Development({ data }: { data: Data }) {
  const [task, setTask] = useState("min3");
  const [measure, setMeasure] = useState<Measure>("mae");
  const pick = (rows: Performance[]) => rows.filter((r) => r.task === task && r.use !== "population");
  const both = [
    ...pick(data.frequentist).map((r) => ({ ...r, fit: "Fitted by maximum likelihood (frequentist)" })),
    ...pick(data.bayesian).map((r) => ({ ...r, fit: "Fitted by Bayesian sampling, same patients" })),
  ];
  const rows: IntervalRow[] = both.map((r) => ({
    key: `${r.fit}${r.model}${r.use}`,
    group: r.fit,
    label: name(r),
    note: r.model,
    estimate: r[measure],
    low: r[`${measure}_low`],
    high: r[`${measure}_high`],
    text: measureText(r, measure),
    detail: `${count(r.patients)} patients, ${count(r.eyes)} eyes. Average width of the 95% forecast interval: ${num(r.width95, 1)} dB.`,
    tone: r.model === "M3" && r.use === "own_eye" ? "main" : "quiet",
  }));
  const setting = MEASURES[measure];
  return (
    <Panel
      title="Forecast error by model"
      evidence="development"
      sources={data.sources}
      table={{
        name: `development_performance_${task}`,
        caption: `${TASKS.find((t) => t.key === task)!.label}. Ten-fold cross-validation in development patients.`,
        columns: ["Model", "Fit", "Patients", "Eyes", "MAE, dB", "RMSE, dB", "CRPS, dB", "95% coverage", "Mean error, dB"],
        kinds: ["text", "text", "number", "number", "number", "number", "number", "number", "number"],
        rows: both.map((r) => [
          `${r.model} ${name(r)}`,
          r.fit.includes("Bayesian") ? "Bayesian" : "Frequentist",
          count(r.patients),
          count(r.eyes),
          measureText(r, "mae"),
          measureText(r, "rmse"),
          measureText(r, "crps"),
          measureText(r, "coverage95"),
          num(r.bias, 2, true),
        ]),
        raw: {
          columns: ["fit", ...Object.keys(data.frequentist[0]!)],
          rows: both.map(({ fit, ...r }) => [fit, ...Object.values(r)]),
        },
      }}
    >
      <div className="filters">
        <div className="field">
          <label htmlFor="measure">Measure</label>
          <select id="measure" value={measure} onChange={(e) => setMeasure(e.target.value as Measure)}>
            {Object.entries(MEASURES).map(([key, m]) => (
              <option key={key} value={key}>
                {m.label}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="task">Eyes and history</label>
          <select id="task" value={task} onChange={(e) => setTask(e.target.value)}>
            {TASKS.map((t) => (
              <option key={t.key} value={t.key}>
                {t.label}
              </option>
            ))}
          </select>
        </div>
      </div>
      <IntervalChart
        description={`${setting.label} of each model in development patients, with 95% intervals.`}
        rows={rows}
        unit={setting.unit}
        mark={measure === "coverage95" ? 0.95 : undefined}
        tickFormat={measure === "coverage95" ? (v) => percent(v, 0) : undefined}
      />
      {!pick(data.bayesian).length && (
        <p className="small soft">The Bayesian models were not run with a shortened history, so only the first group is shown.</p>
      )}
      <p className="small soft">
        Bars are 95% intervals from resampling patients. They overlap because the same patients appear in every row. The
        paired differences below are the right comparison. Groups with different minimum histories contain different eyes
        and should not be compared with each other.
      </p>
    </Panel>
  );
}

function Gains({ data }: { data: Data }) {
  const own = (g: string) => g.replace(" own_eye", "");
  const frequentist = data.frequentist_gains.filter(
    (g) => g.task === "min3" && g.model === "M3 own_eye" && g.loss === "MAE" && !g.comparator.includes("population"),
  );
  const bayesian = data.bayesian_gains.filter((g) => g.task === "min3" && g.model === "M4 own_eye" && g.loss !== "pinball 5%");
  const lines = [
    ...frequentist.map((g) => ({ g, group: "Mixed model (M3), gain in mean absolute error over" })),
    ...bayesian.map((g) => ({ g, group: "Skewed slopes (M4) over the mixed model (M3), Bayesian fits" })),
  ];
  const label = (g: (typeof lines)[number]["g"]) =>
    g.model.startsWith("M4") ? (g.loss === "MAE" ? "Mean absolute error" : g.loss) : MODEL[own(g.comparator)]!;
  return (
    <Panel
      title="Paired gains of the mixed model"
      evidence="development"
      sources={data.sources}
      table={{
        name: "development_gains",
        caption: "Loss of the comparator minus loss of the model, patients weighted equally. Eyes with at least 3 earlier exams.",
        columns: ["Compared with", "Model", "Loss", "Patients", "Gain (95% interval), dB"],
        kinds: ["text", "text", "text", "number", "number"],
        rows: lines.map(({ g }) => [
          `${own(g.comparator)} ${MODEL[own(g.comparator)]}`,
          own(g.model),
          g.loss,
          count(g.patients),
          estimate(g.gain, g.gain_low, g.gain_high, 3, true),
        ]),
        raw: { columns: Object.keys(lines[0]!.g), rows: lines.map(({ g }) => Object.values(g)) },
      }}
    >
      <IntervalChart
        description="Gain in forecast error over each comparator in development patients, with 95% intervals."
        rows={lines.map(({ g, group }) => ({
          key: `${g.model}${g.comparator}${g.loss}`,
          group,
          label: label(g),
          estimate: g.gain,
          low: g.gain_low,
          high: g.gain_high,
          text: `${estimate(g.gain, g.gain_low, g.gain_high, 3, true)} dB`,
          detail: `${count(g.patients)} patients. Values above zero mean a smaller error than the comparator.`,
          tone: g.model.startsWith("M3") ? "main" : "quiet",
        }))}
        unit="Gain in dB. Values to the right of zero are better."
        zero
        valueWidth="14.5rem"
      />
      <p>
        The gain over a separate line per eye is large because such a line extends the noise of a few exams. The gain over
        the mean of earlier exams is small. Curved time and skewed slopes gave no clear gain, and adding the other eye's
        exams did not help: <Claim id="gain_other_eye" /> dB.
      </p>
    </Panel>
  );
}

function Failed({ data }: { data: Data }) {
  return (
    <Panel title="Models that failed their checks" evidence="development" sources={data.sources}>
      <ul className="points text">
        <li>
          <strong>M5, noise that depends on damage and a shift at the first exam.</strong> In calibration,{" "}
          <Claim id="sbc_m5_share" /> of its fits failed, and it missed one of the planned checks against the data. Its
          forecasts are not used as evidence and are not shown here.
        </li>
        <li>
          <strong>M6, a model of every test location.</strong> <Claim id="m6_attempts" /> attempts met the computing
          criteria, so it was not fitted.
        </li>
        <li>
          <strong>M3 without the eye's own history.</strong> With population values alone the error was{" "}
          <Claim id="mae_population" /> dB. Almost all of the forecast comes from the eye's own exams.
        </li>
      </ul>
      <details>
        <summary>Acceptance checks that were not met</summary>
        <ul className="points small">
          {data.bayesian_acceptance
            .filter((a) => !a.met)
            .map((a) => (
              <li key={a.rule}>
                {a.rule}: {a.value}. Limit: {a.limit}.
              </li>
            ))}
        </ul>
      </details>
    </Panel>
  );
}

const YEARS: Record<string, string> = { "1-2": "1 to 2 years", "2-3": "2 to 3 years", "3-5": "3 to 5 years", "5-8": "5 to 8 years", ">8": "More than 8 years" };

function Reliability({ data }: { data: Data }) {
  const rows = data.reliability.filter((r) => r.by === "years");
  return (
    <Panel
      title="How much of a measured slope is real"
      evidence="development"
      sources={data.sources}
      table={{
        name: "slope_reliability",
        caption: "Median reliability of an eye's slope by length of follow-up",
        columns: ["Follow-up", "Patients", "Eyes", "Median reliability", "SD of measured slopes, dB/year", "SD of modeled slopes, dB/year"],
        kinds: ["text", "number", "number", "number", "number", "number"],
        rows: rows.map((r) => [
          YEARS[r.group],
          count(r.patients),
          count(r.eyes),
          percent(r.median_reliability, 0),
          num(r.observed_slope_sd, 2),
          num(r.model_slope_sd, 2),
        ]),
        raw: { columns: Object.keys(rows[0]!), rows: rows.map((r) => Object.values(r)) },
      }}
    >
      <IntervalChart
        description="Median reliability of the slope of one eye, by length of follow-up."
        rows={rows.map((r) => ({
          key: String(r.group),
          label: YEARS[r.group]!,
          estimate: r.median_reliability,
          text: percent(r.median_reliability, 0),
          detail: `${count(r.eyes)} eyes of ${count(r.patients)} patients. Measured slopes spread by ${num(r.observed_slope_sd, 2)} dB/year, modeled slopes by ${num(r.model_slope_sd, 2)}.`,
        }))}
        unit="Share of the variation between slopes that is real"
        domain={[0, 1]}
        tickFormat={(v) => percent(v, 0)}
        valueWidth="4rem"
      />
      <ul className="points text">
        <li>
          One field differs from the eye's own course by <Claim id="residual_sd" /> dB (standard deviation). The noise grows
          with damage, from <Claim id="noise_mild" /> dB in the mildest group to <Claim id="noise_severe" /> dB in badly
          damaged eyes. The main model ignores this, and its 95% intervals then cover only{" "}
          <Claim id="cover_m3_damaged" /> in the worst group.
        </li>
        <li>
          The interval for one eye's slope is <Claim id="slope_width" /> dB/year wide at the median, and it includes zero in{" "}
          <Claim id="slope_zero" /> of eyes. The model does not identify fast progressors one by one.
        </li>
        <li>
          The average slope, <Claim id="slope_mean" /> dB/year, depends on follow-up. These patients were treated and were
          not all diagnosed with glaucoma, so it is neither a natural rate nor a treatment effect.
        </li>
      </ul>
    </Panel>
  );
}

export default function Forecasting() {
  const confirmatory = useData("confirmatory");
  const data = useData("forecasting");
  return (
    <Page
      name="Forecasting"
      title="Forecasting the next visual fields"
      lead={
        <>
          <p>
            Each model sees an eye's earlier exams and forecasts its mean total deviation (<Term is="mtd" />) one to
            three years later. The mixed model borrows strength from other patients and pulls noisy slopes toward the
            average.
          </p>
          <p className="small soft">
            Errors are graded with the <Term is="mae">mean absolute error</Term> and the <Term is="crps">CRPS</Term>.
          </p>
        </>
      }
    >
      <Section
        title="The protected test"
        intro={
          <p>
            <Claim id="c_patients" /> patients and <Claim id="c_eyes" /> eyes for H1 and H2, and <Claim id="c_risk_patients" />{" "}
            patients for H3. None of them helped to build a model. The test ran once.
          </p>
        }
      >
        {confirmatory.data ? (
          <>
            <DecisionBoard data={confirmatory.data} />
            <ProtectedNumbers data={confirmatory.data} />
          </>
        ) : (
          <Loading failed={confirmatory.failed} what="protected results" />
        )}
      </Section>

      <Section
        divide
        title="Development results"
        intro={
          <p>
            Everything below comes from the patients used to build the models, by cross-validation. These results shaped
            the study and do not confirm it.
          </p>
        }
      >
        {data.data ? (
          <>
            <Development data={data.data} />
            <Gains data={data.data} />
            <Notice>
              <p>
                <strong>Frequentist and Bayesian fits agree.</strong> The average slope of the mixed model differs by{" "}
                <Claim id="b_slope_gap" /> dB/year between the two. Both use the same patients, so the second is a check of the
                first and not a replication.
              </p>
            </Notice>
            <Failed data={data.data} />
          </>
        ) : (
          <Loading failed={data.failed} what="development results" />
        )}
      </Section>

      <Section title="What measurement noise allows">
        {data.data ? <Reliability data={data.data} /> : <Loading failed={data.failed} what="development results" />}
      </Section>
    </Page>
  );
}
