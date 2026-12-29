import { Claim } from "../components/Claim";
import { DataTable } from "../components/DataTable";
import { DocumentLink } from "../components/DocumentLink";
import { Loading, Notice, Page, Section } from "../components/Page";
import { Panel } from "../components/Panel";
import { useData, type Level, type Methods as Data } from "../lib/data";
import { count } from "../lib/format";

const COHORT: Record<string, string> = {
  rate: "Rate cohort, trains the models",
  forecast: "Forecasting cohort, H1 and H2",
  risk: "Risk cohort, H3",
  grape_association: "GRAPE cohort, RNFL",
};
const DATASET: Record<string, string> = { uwhvf: "UWHVF", grape: "GRAPE", lei_sfd: "LEI-SFD" };
export const LEVEL: Record<Level, { label: string; meaning: string }> = {
  exact: { label: "Exact", meaning: "Every value is identical" },
  numerical: { label: "Numerical", meaning: "Differences only in the last digits, within the tolerance" },
  statistical: { label: "Statistical", meaning: "Differences within simulation error" },
  outside: { label: "Some values outside", meaning: "At least one value outside its tolerance" },
  partial: { label: "Partial", meaning: "Only a part was rebuilt" },
  untested: { label: "Untested", meaning: "Not rebuilt in full on this computer" },
  "not rebuilt": { label: "Not rebuilt, on purpose", meaning: "A second run of the protected test is not allowed" },
};

function Flow({ data }: { data: Data }) {
  return (
    <Panel
      title="From all records to each cohort"
      evidence="design"
      sources={data.sources}
      table={{
        name: "cohort_flow",
        caption: "What is left after each rule, in order",
        columns: ["Rule", "Cohort", "People", "Eyes", "Exams"],
        kinds: ["text", "text", "number", "number", "number"],
        rows: data.flow.map((f) => [f.rule, COHORT[f.cohort], count(f.patients), count(f.eyes), count(f.exams)]),
        raw: { columns: Object.keys(data.flow[0]!), rows: data.flow.map((f) => Object.values(f)) },
      }}
    >
      <DataTable
        caption="Final cohorts and how they were split"
        columns={["Cohort", "Part", "People", "Eyes", "Exams"]}
        kinds={["text", "text", "number", "number", "number"]}
        rows={data.partitions.map((p) => [
          COHORT[p.cohort] ?? "All UWHVF records",
          p.partition === "protected" ? "Protected" : "Development",
          count(p.patients),
          count(p.eyes),
          count(p.exams),
        ])}
      />
      <p className="small soft">
        People are record numbers in UWHVF. “Show as a table” lists every eligibility rule with the number left
        after it.
      </p>
    </Panel>
  );
}

function Reproduction({ data }: { data: Data }) {
  const r = data.reproduction;
  const levels = [...new Set(r.rebuilds.flatMap((b) => [b.linux_level, b.windows_level]))];
  return (
    <Panel
      title="What was rebuilt, and how well it agreed"
      evidence="design"
      sources={data.sources}
      table={{
        name: "values_outside_tolerance",
        caption: `The ${count(r.outside)} values outside their tolerance on the second computer`,
        columns: ["What", "Table", "Phase", "Values", "Difference"],
        kinds: ["text", "path", "text", "number", "text"],
        rows: r.outside_detail.map((o) => [o.column, o.table, o.phase, count(o.cells), o.difference]),
        raw: { columns: Object.keys(r.outside_detail[0]!), rows: r.outside_detail.map((o) => Object.values(o)) },
      }}
    >
      <DataTable
        caption="Fresh copies of the repository on a second Linux folder and on a Windows desktop"
        columns={["Part of the study", "Linux", "Linux, details", "Windows", "Windows, details"]}
        rows={r.rebuilds.map((b) => [
          b.phase.match(/^\d/) ? `Phase ${b.phase}` : b.phase,
          LEVEL[b.linux_level].label,
          b.linux,
          LEVEL[b.windows_level].label,
          b.windows,
        ])}
      />
      <dl className="facts small">
        {levels.map((level) => (
          <div key={level}>
            <dt>{LEVEL[level].label}</dt>
            <dd>{LEVEL[level].meaning}</dd>
          </div>
        ))}
      </dl>
      <ul className="points text">
        <li>
          <strong>
            {count(r.outside)} of {count(r.compared)} values fell outside tolerances set beforehand.
          </strong>{" "}
          All of them describe simulated data, mostly counts of fits that stopped at a convergence limit. They are kept, not
          explained away. No conclusion rests on them.
        </li>
        <li>
          <strong>The project as a whole has not been independently reproduced.</strong> Phases 3, 4A and 7 were not rebuilt
          in full, nothing was rebuilt on macOS, and both runs were made within this project.
        </li>
        <li>
          <strong>From Phase 5 until the public release, no hosted check ran.</strong> GitHub Actions started no jobs
          because of a billing limit, so that code was tested outside GitHub. The checks run again since the release.
        </li>
      </ul>
    </Panel>
  );
}

export default function Methods() {
  const { data, failed } = useData("methods");
  return (
    <Page
      name="Methods"
      title="Methods and reproducibility"
      lead={
        <p>
          The analysis plan was frozen in the project's version history before any outcome model was fitted. It was not
          registered outside the project. One amendment, to the RNFL estimator, was made on synthetic evidence.
        </p>
      }
    >
      <Section title="Data and patients">
        {data ? (
          <>
            <div className="panel">
              <DataTable
                caption="Sources and their licenses"
                columns={["Dataset", "Full title", "Version", "Data license", "Synthetic"]}
                rows={Object.entries(data.datasets).map(([key, d]) => [
                  DATASET[key],
                  d.title,
                  d.version,
                  d.data_license,
                  d.is_synthetic === "True" ? "Yes" : "No",
                ])}
              />
            </div>
            <Flow data={data} />
          </>
        ) : (
          <Loading failed={failed} what="methods data" />
        )}
        <ul className="points text">
          <li>
            <strong>Everything is grouped by person.</strong> Both eyes and all visits of a person are in the same part and
            the same cross-validation fold. <Claim id="uw_pairs" /> pairs of record numbers looked like the same person, and
            one record of each was dropped. They are suspected repeats, not confirmed ones.
          </li>
          <li>
            <strong>The split came first.</strong> Three in ten record numbers were set aside before any model was fitted.
            Protected measurements were read for validation and cohort building, but no forecast or test was computed for them
            before the approved run.
          </li>
        </ul>
      </Section>

      <Section title="Models">
        <ul className="points text">
          <li>
            <strong>M0</strong> forecasts the mean of the eye's earlier exams. <strong>M1</strong> draws a separate
            least-squares line for each eye. <strong>M2</strong> gives every eye its own level and one common slope.
          </li>
          <li>
            <strong>M3</strong>, the main model, is a linear mixed model with eyes nested in patients, each with a random
            level and slope. It was fitted by maximum likelihood in R (lme4) and by Bayesian sampling in Stan.
          </li>
          <li>
            <strong>M4</strong> lets patient slopes be skewed toward fast loss. It fitted the development data better, but part
            of that could be noise that grows with damage, so the skew is not treated as confirmed biology.
          </li>
          <li>
            <strong>M5 and M6</strong> failed their checks or were not feasible. <strong>M7</strong> adds curved time and is
            exploratory.
          </li>
          <li>
            <strong>The RNFL analysis</strong> models baseline sensitivity and later change together, so that the comparison is
            at equal true baseline and not at equal noisy baseline. <strong>H3</strong> is a linear model of the later slope on
            age, MTD and pattern standard deviation.
          </li>
        </ul>
      </Section>

      <Section title="Checks before use">
        <ul className="points text">
          <li>
            <strong>Known answers.</strong> Each model first had to recover the truth in made-up data. In the check of the
            forecasting models <Claim id="p2_failed" /> fits failed. The check of the Bayesian mixed model used{" "}
            <Claim id="sbc_m3" />.
          </li>
          <li>
            <strong>The simulator.</strong> <Claim id="closed_form" /> comparisons with closed-form power agreed,{" "}
            <Claim id="lme4_match" /> trials matched lme4, and <Claim id="proudfoot" /> published detectable differences were
            reproduced.
          </li>
          <li>
            <strong>Volume.</strong> <Claim id="designs" /> core designs with <Claim id="analyses" /> analyses, then{" "}
            <Claim id="n_6b" /> analyses of enrichment and schedules. Failed fits are counted and shown, never dropped.
          </li>
        </ul>
      </Section>

      <Section title="The protected test">
        <ol className="points text">
          <li>The three hypotheses, their tests and their useful sizes were frozen, and all models were fixed by checksum.</li>
          <li>
            The program was rehearsed on made-up data: <Claim id="rehearsed" /> scenarios behaved as specified.
          </li>
          <li>The owner approved one run. A gate refuses to start without that approval, a clean tagged version and matching files.</li>
          <li>Predictions were written and sealed by checksum. Only then were the outcomes opened.</li>
          <li>
            Two-sided t-tests on patient-level gains were corrected with Holm's method, which keeps the chance of
            any false claim at 5% or less when the tests themselves are exact.
          </li>
          <li>The gate has refused every later run. The results are kept whatever they show.</li>
        </ol>
        <Notice>
          <p>
            <strong>A weakness known before the run.</strong> The t-test is approximate for skewed gains. In rehearsal the
            false-positive rate was at most <Claim id="fw_dev" /> with gains shaped like those in development. With the skew
            reversed it reached <Claim id="fw_mirror" />.
          </p>
        </Notice>
      </Section>

      <Section title="Reproduction">
        {data ? <Reproduction data={data} /> : <Loading failed={failed} what="reproduction record" />}
      </Section>

      <Section title="How numbers reach this site">
        <ul className="points text">
          <li>
            One command reads a fixed list of accepted result files and writes the data files of this site. The list cannot
            name patient data, individual predictions, slopes or model files.
          </li>
          <li>
            Values keep the precision of their source and are rounded once, when shown. Numbers inside sentences come from the{" "}
            <DocumentLink id="docs/CLAIM_EVIDENCE_REGISTER">claim-to-evidence register</DocumentLink>, where the rounding of
            each was verified.
          </li>
          <li>
            A manifest stores the checksum of every source and every data file. A check exports everything again and compares
            each byte.
          </li>
          <li>The site computes no statistics. It filters, rounds and draws.</li>
        </ul>
      </Section>
    </Page>
  );
}
