import { Claim } from "../components/Claim";
import { DataTable } from "../components/DataTable";
import { DecisionBoard } from "../components/DecisionBoard";
import { DocumentLink } from "../components/DocumentLink";
import { Evidence } from "../components/Evidence";
import { Loading, Notice, Page, Section } from "../components/Page";
import { Term } from "../components/Term";
import { useData } from "../lib/data";
import type { EvidenceType } from "../lib/evidence";
import { count } from "../lib/format";
import { href } from "../router";
import type { ReactNode } from "react";

function Finding({ evidence, title, to, link, children }: { evidence: EvidenceType; title: string; to: string; link: string; children: ReactNode }) {
  return (
    <article className="finding">
      <header>
        <h3>{title}</h3>
        <Evidence type={evidence} />
      </header>
      <p>{children}</p>
      <p>
        <a href={href(to)}>{link}</a>
      </p>
    </article>
  );
}

const DATASETS = [
  { id: "uwhvf", name: "UWHVF", used: "Forecasting models and all three tests", kind: "development" as const },
  { id: "grape", name: "GRAPE", used: "RNFL thickness and later loss", kind: "observational" as const },
  { id: "lei_sfd", name: "LEI-SFD", used: "Joint model of scans and fields", kind: "synthetic" as const },
];

export default function Overview() {
  const confirmatory = useData("confirmatory");
  const methods = useData("methods");
  return (
    <Page
      name="OphthaStat"
      title="How well can visual field loss be forecast?"
      lead={
        <>
          <p>
            Glaucoma slowly takes away side vision. Doctors follow it with visual field tests, which are so noisy that real
            change is hard to see for years. OphthaStat is a statistical study of that problem. It uses open data to ask how
            well future tests can be forecast, and what the noise means for clinical trials of new treatments.
          </p>
          <p className="small soft">
            For research only. This is not a diagnostic tool, it makes no predictions about a person, and it does not
            recommend treatment. The simulated treatments are invented.
          </p>
        </>
      }
    >
      <Section title="What the study does">
        <dl className="findings about">
          <div className="finding">
            <dt>Follows vision over time</dt>
            <dd>
              It compares simple rules with <strong>mixed-effects models</strong>, which combine an eye's own few tests with
              what many other patients show.
            </dd>
          </div>
          <div className="finding">
            <dt>States how sure a forecast is</dt>
            <dd>
              <strong>Bayesian models</strong> give a range of plausible outcomes for each forecast, and the study checks
              whether those ranges are honest.
            </dd>
          </div>
          <div className="finding">
            <dt>Looks at the retina</dt>
            <dd>
              It asks whether a thicker nerve fiber layer, measured by a scan, goes with slower loss of vision later.
            </dd>
          </div>
          <div className="finding">
            <dt>Plays out clinical trials</dt>
            <dd>
              <strong>Monte Carlo simulation</strong> runs thousands of invented trials on a computer to compare how many
              people must be screened, enrolled and tested, and how often a trial reaches the right answer.
            </dd>
          </div>
        </dl>
      </Section>

      <Section
        title="Three questions, tested once on patients set aside"
        intro={
          <p>
            The hypotheses, the models and the useful sizes were fixed first. Then the program ran a single time on the
            protected patients. One hypothesis was supported, and two were not shown.
          </p>
        }
      >
        {confirmatory.data ? (
          <DecisionBoard data={confirmatory.data} />
        ) : (
          <Loading failed={confirmatory.failed} what="protected results" />
        )}
        <p>
          <a href={href("/forecasting")}>See the test and the development results in full</a>
        </p>
      </Section>

      <Section
        title="What else the study found"
        intro={<p>None of these results is confirmatory. Each one carries the kind of evidence behind it.</p>}
      >
        <div className="findings">
          <Finding evidence="development" title="Slopes from a few years are mostly noise" to="/forecasting" link="Read about measurement variability">
            With two to three years of follow-up, only <Claim id="reliability_2" /> of the variation between measured
            slopes reflects real differences between eyes. After more than eight years it is{" "}
            <Claim id="reliability_8" />.
          </Finding>
          <Finding evidence="observational" title="Thicker nerve fiber layers went with slower loss" to="/biomarker" link="See how the estimate changes">
            In <Claim id="e1_patients" /> patients the difference was <Claim id="beta_star" /> dB/year per 10 µm. The
            size depends on the adjustment, and with one eye per patient the interval includes zero. This is an
            association and not a validated biomarker.
          </Finding>
          <Finding evidence="simulated" title="Smaller trials did not need fewer exams" to="/trials" link="Explore the simulated trials">
            Selecting the best 25% on a weak risk score lowered the number randomized from <Claim id="e_plain" /> to{" "}
            <Claim id="e_w25" />, but the trial needed <Claim id="x_w25" /> times as many exams. With a score that carries
            no information it needed <Claim id="x_n25" /> times as many.
          </Finding>
          <Finding evidence="simulated" title="No analysis was safe under every kind of dropout" to="/trials" link="See where each method failed">
            In the worst pattern the mixed model declared an inactive drug effective in <Claim id="f_opp_mixed" /> of
            trials. Two-stage slopes failed in another pattern, with <Claim id="f_obs_two" />.
          </Finding>
          <Finding evidence="synthetic" title="Scans added little to a good model of fields" to="/biomarker" link="See the synthetic comparison">
            In made-up patients, adding scans to a model that already pools fields changed its forecast error by{" "}
            <Claim id="j_cb" /> dB. This says nothing about scans in real patients.
          </Finding>
          <Finding evidence="design" title="Most conclusions depend on something" to="/robustness" link="Search all conclusions">
            Of <Claim id="n_conclusions" /> conclusions, <Claim id="n_robust" /> held in every relevant check,{" "}
            <Claim id="n_sensitive" /> changed in size or certainty, <Claim id="n_reversed" /> reversed in at least one
            check and <Claim id="n_unresolved" /> stayed open.
          </Finding>
        </div>
      </Section>

      <Section title="The data" intro={<p>Three public datasets. They were never pooled.</p>}>
        {methods.data ? (
          <div className="panel">
            <DataTable
              caption="Everything recorded, before any eligibility rule"
              columns={["Dataset", "People", "Eyes", "Exams", "Evidence", "Used for"]}
              kinds={["text", "number", "number", "number", "text", "text"]}
              rows={DATASETS.map(({ id, name, used, kind }) => {
                const row = methods.data!.counts.find((c) => c.dataset === id)!;
                return [
                  name,
                  count(row.patients),
                  count(row.eyes),
                  count(row.exams),
                  <Evidence type={kind} />,
                  used,
                ];
              })}
            />
            <p className="small soft">
              UWHVF does not record a diagnosis, so its patients are not described as glaucoma patients. Its people are
              counted by record number, and those include <Claim id="uw_pairs" /> suspected repeated people.
            </p>
          </div>
        ) : (
          <Loading failed={methods.failed} what="dataset counts" />
        )}
      </Section>

      <Section title="How the work was done">
        <ul className="points text">
          <li>
            <strong>Patients were split before any model was fitted.</strong> Both eyes and all visits of a person stay in
            one part, and <Claim id="protected_records" /> record numbers were set aside.
          </li>
          <li>
            <strong>Models were checked on data with known answers first.</strong> That caught an estimator that removed
            the term its own target depends on. The change is recorded as an amendment to the plan.
          </li>
          <li>
            <strong>The protected test was sealed.</strong> Predictions were written and checksummed before the outcomes
            were opened, and the three p-values were corrected with <Term is="holm">Holm's method</Term>.
          </li>
          <li>
            <strong>Trials were simulated at scale.</strong> <Claim id="analyses" /> and <Claim id="n_6b" /> analyses in
            two studies, with zero failed fits, and with published formulas as a check.
          </li>
          <li>
            <strong>Numbers are not typed.</strong> Every value on this site is read from a result file whose checksum is
            stored with it.
          </li>
        </ul>
        <p>
          <a href={href("/methods")}>Read the methods</a>
        </p>
      </Section>

      <Section title="Can it be reproduced?">
        {methods.data ? (
          <Notice>
            <p>
              On a second computer with another operating system, {count(methods.data.reproduction.inside)} of{" "}
              {count(methods.data.reproduction.compared)} compared values agreed within tolerances set beforehand.{" "}
              <strong>{count(methods.data.reproduction.outside)} did not.</strong> All of those describe simulated data.
              Three phases were not rebuilt in full anywhere, so the project as a whole has not been independently
              reproduced.
            </p>
          </Notice>
        ) : (
          <Loading failed={methods.failed} what="reproduction record" />
        )}
        <p>
          <a href={href("/methods")}>See what was rebuilt and what was not</a>
        </p>
      </Section>

      <Section title="Read the study">
        <ul className="points">
          <li>
            <DocumentLink id="docs/FINAL_RESEARCH_REPORT">Final research report</DocumentLink>, the full manuscript
          </li>
          <li>
            <DocumentLink id="docs/FINAL_RESEARCH_BRIEF">Research brief</DocumentLink>, two pages
          </li>
          <li>
            <a href={href("/documents")}>All documents</a>
          </li>
        </ul>
      </Section>
    </Page>
  );
}
