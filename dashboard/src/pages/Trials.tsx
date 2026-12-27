import { useMemo, useState, type ReactNode } from "react";
import { Claim } from "../components/Claim";
import { DataTable } from "../components/DataTable";
import { Evidence } from "../components/Evidence";
import { IntervalChart, Legend, type IntervalRow } from "../components/IntervalChart";
import { Loading, Notice, Page, Section } from "../components/Page";
import { Panel } from "../components/Panel";
import { PowerChart } from "../components/PowerChart";
import { Term } from "../components/Term";
import { useData, type StressData, type TrialData } from "../lib/data";
import { download, toCsv } from "../lib/csv";
import {
  available, curve, FILTERS, match, noSize, options, readFilters, STATUS, unpack, validPower,
  type FilterKey, type Filters, type Trial,
} from "../lib/explorer";
import { count, interval, num, percent } from "../lib/format";
import { replaceQuery, useRoute } from "../router";

type Power = "80" | "90";
const PAGE = 20;

function Flag({ children }: { children: ReactNode }) {
  return (
    <span className="flag">
      <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" style={{ flex: "none", marginTop: 3 }}>
        <path d="M8 1.5l7 13H1z" fill="none" stroke="currentColor" strokeWidth="1.8" />
        <path d="M8 6v4.2M8 11.7v1.4" stroke="currentColor" strokeWidth="1.8" />
      </svg>
      {children}
    </span>
  );
}

function typeOne(t: Trial): { value: number; low: number; high: number; replicates: number; repeated: boolean } | null {
  if (t.recheck !== null)
    return { value: t.recheck, low: t.recheck_low!, high: t.recheck_high!, replicates: t.recheck_replicates!, repeated: true };
  if (t.type_i !== null)
    return { value: t.type_i, low: t.type_i_low!, high: t.type_i_high!, replicates: t.type_i_replicates!, repeated: false };
  return null;
}

function typeOneText(t: Trial): string {
  const e = typeOne(t);
  return e ? `${percent(e.value)} (${percent(e.low)} to ${percent(e.high)})` : "Not checked for this design";
}

/** What tells the matching designs apart: the values of every filter that is not set. */
function describe(t: Trial, filters: Filters, names: TrialData["names"]): string {
  const parts = FILTERS.filter(({ key }) => !filters[key] && !(key === "other" && t.other === "base")).map(({ key }) =>
    key === "share" ? (t.share === 1 ? "everyone" : `best ${percent(t.share, 0)}`) : names[key]?.[String(t[key])] ?? String(t[key]),
  );
  return parts.join(", ") || t.design;
}

function Results({ found, filters, power, data, selected, onSelect }: { found: Trial[]; filters: Filters; power: Power; data: TrialData; selected: Trial; onSelect: (id: string) => void }) {
  const [limit, setLimit] = useState(PAGE);
  const shown = found.slice(0, limit);
  function save() {
    const flat = found.map((t) => {
      const { size80, size90, ...rest } = t;
      return [...Object.values(rest), ...data.size_columns.map((c) => size80?.[c as keyof typeof size80]), ...data.size_columns.map((c) => size90?.[c as keyof typeof size90])];
    });
    const { size80: _a, size90: _b, ...rest } = found[0]!;
    const columns = [...Object.keys(rest), ...data.size_columns.map((c) => `${c}_80`), ...data.size_columns.map((c) => `${c}_90`)];
    download("simulated_designs.csv", toCsv(["label", ...columns], flat.map((row) => [data.label, ...row] as never)));
  }
  return (
    <div className="panel" id="designs">
      <header>
        <h3>
          {count(found.length)} simulated {found.length === 1 ? "design" : "designs"}
        </h3>
        <Evidence type="simulated" />
      </header>
      <div className="table-wrap" data-long="true" tabIndex={0} role="region" aria-label="Matching designs">
        <table>
          <caption>In the order of the study plan, not ranked. Sizes are for {power}% power. Choose a design to see its details.</caption>
          <thead>
            <tr>
              <th scope="col">Design</th>
              <th scope="col" className="n">Randomized</th>
              <th scope="col" className="n">Screened</th>
              <th scope="col" className="n">All exams</th>
              <th scope="col">
                Type I error
              </th>
            </tr>
          </thead>
          <tbody>
            {shown.map((t) => {
              const size = t[`size${power}`];
              const none = noSize(t, power);
              const bad = t.status === "inflated" || t.status === "wrong";
              return (
                <tr key={t.id} data-selected={t.id === selected.id} data-trial={t.id}>
                  <th scope="row">
                    <button type="button" className="link-button pick" aria-pressed={t.id === selected.id} onClick={() => onSelect(t.id)}>
                      {describe(t, filters, data.names)}
                    </button>
                  </th>
                  {none ? (
                    <td colSpan={3} className="soft">
                      {bad ? <Flag>{none}</Flag> : none}
                    </td>
                  ) : (
                    <>
                      <td className="n">{count(size!.randomised)}</td>
                      <td className="n">{size!.screened === null ? "not modeled" : count(size!.screened)}</td>
                      <td className="n">{size!.exams_total === null ? "not modeled" : count(size!.exams_total)}</td>
                    </>
                  )}
                  <td>{bad ? <Flag>{percent(typeOne(t)?.value)}</Flag> : percent(typeOne(t)?.value)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="row">
        {found.length > limit && (
          <button type="button" className="button" onClick={() => setLimit(limit + PAGE)}>
            Show {count(Math.min(PAGE, found.length - limit))} more
          </button>
        )}
        <button type="button" className="link-button" onClick={save}>
          Download these designs as CSV
        </button>
      </div>
    </div>
  );
}

function Fact({ name, children }: { name: ReactNode; children: ReactNode }) {
  return (
    <div>
      <dt>{name}</dt>
      <dd>{children}</dd>
    </div>
  );
}

function Detail({ t, power, data }: { t: Trial; power: Power; data: TrialData }) {
  const powers = useData(validPower(t) ? "trial_power" : null);
  const size = t[`size${power}`];
  const none = noSize(t, power);
  const bad = t.status === "inflated" || t.status === "wrong";
  const e = typeOne(t);
  const points = powers.data ? curve(powers.data, t) : [];
  const n = data.names;
  return (
    <div className="panel" data-detail={t.id}>
      <header>
        <h3>{t.design}</h3>
        <Evidence type="simulated" />
      </header>
      <p className="small soft">
        Analyzed with: {n.estimator![t.estimator]}. {n.effect![t.effect]}, {n.noise![t.noise]}, {n.schedule![t.schedule]}.
        Dropout: {n.dropout![t.dropout]}.
      </p>
      {bad && (
        <Notice tone="warn">
          <p>
            <strong>This analysis does not keep its false-positive rate.</strong> It declared an inactive treatment
            effective in {percent(e?.value)} of trials, against a target of 5%. Its share of significant trials is not
            power, and no sample size is given.
          </p>
        </Notice>
      )}
      <div className="two">
        <div className="stack">
          <h4>Size for {power}% power</h4>
          {none ? (
            <p data-nosize>{none}.</p>
          ) : (
            <dl className="facts">
              <Fact name="Patients per arm">
                {count(size!.per_arm)} (simulation interval {interval(size!.low!, size!.high!, 0)})
              </Fact>
              <Fact name="Patients randomized">{count(size!.randomised)}</Fact>
              <Fact name="People screened">
                {size!.screened === null ? "Screening was not modeled in Phase 6A" : count(size!.screened)}
              </Fact>
              <Fact name="Exams before randomization">
                {size!.exams_before === null ? "Not modeled in Phase 6A" : count(size!.exams_before)}
              </Fact>
              <Fact name="Exams completed in the trial">{count(size!.exams_trial)}</Fact>
              {size!.exams_total !== null && <Fact name="All exams">{count(size!.exams_total)}</Fact>}
              {t.strategy !== "none" && size!.randomised_ratio !== null && size!.exams_ratio !== null && (
                <Fact name="Against no enrichment">
                  {num(size!.randomised_ratio, 2)} times the patients, {num(size!.exams_ratio, 2)} times the exams
                </Fact>
              )}
            </dl>
          )}
          <dl className="facts">
            <Fact name="Exams per patient">{count(t.exams)} planned</Fact>
            <Fact name="Duration">
              {count(t.months)} months of treatment
              {t.months_before ? `, after ${count(t.months_before)} ${t.months_before === 1 ? "month" : "months"} of screening` : ""}
            </Fact>
          </dl>
        </div>
        <div className="stack">
          <h4>Can the analysis be trusted here?</h4>
          <dl className="facts">
            <Fact name={<Term is="typei" />}>
              {bad ? <Flag>{typeOneText(t)}</Flag> : typeOneText(t)}
              <br />
              <span className="small soft">
                {STATUS[t.status]}. {e ? `${count(e.replicates)} trials without an effect${e.repeated ? ", repeated check" : ""}.` : ""}
                {t.checked_in ? " Checked in the same design without this change." : ""}
              </span>
            </Fact>
            <Fact name={t.share_is === "power" ? `Power with ${count(t.check_per_arm)} per arm` : `False claims with ${count(t.check_per_arm)} per arm`}>
              {t.significant === null ? "Not computed" : bad ? <Flag>Not valid power, withheld</Flag> : `${percent(t.significant)} (Monte Carlo standard error ${percent(t.significant_mcse, 2)})`}
            </Fact>
            <Fact name="Assumed effect on the rate">{t.truth === null ? "Not defined for this endpoint" : `${num(t.truth, 3, true)} ${t.unit}`}</Fact>
            <Fact name="Bias of the estimate">
              {t.bias === null
                ? "Not computed for this method"
                : `${num(t.bias, 4, true)} ${t.unit}${t.bias_percent === null ? "" : `, ${num(t.bias_percent, 1, true)}%`} (Monte Carlo standard error ${num(t.bias_mcse, 4)})`}
            </Fact>
            <Fact name="Coverage of the 95% interval">
              {t.coverage === null ? "Not computed for this method" : `${percent(t.coverage)} (Monte Carlo standard error ${percent(t.coverage_mcse, 2)})`}
            </Fact>
            <Fact name="Simulated trials, failed fits">
              {t.fit_replicates === null ? "Not computed" : `${count(t.fit_replicates)}, ${count(t.failed)} failed`}
            </Fact>
          </dl>
        </div>
      </div>
      {points.length > 0 && (
        <div className="stack">
          <h4>Power at the simulated sizes</h4>
          <PowerChart points={points} target={Number(power) / 100} />
          <Legend items={[{ label: "Simulated power with 95% interval", tone: "second", hollow: true }, { label: `Target, ${power}%`, line: true }]} />
          <details>
            <summary>Show as a table</summary>
            <DataTable
              caption="Every size that was simulated for this design"
              columns={["Patients per arm", "Power", "95% interval", "Simulated trials"]}
              kinds={["text", "number", "number", "number"]}
              rows={points.map((p) => [count(p.per_arm), percent(p.power), `${percent(p.low)} to ${percent(p.high)}`, count(p.replicates)])}
            />
          </details>
        </div>
      )}
      <p className="small soft">
        <Term is="mc">Monte Carlo uncertainty</Term> is the only uncertainty in these intervals. The assumptions matter far
        more. When all inputs of the base case varied together over their assumed ranges, the central 95% of sizes per arm ran
        from <Claim id="u_all" />.
      </p>
    </div>
  );
}

function Explorer({ data }: { data: TrialData }) {
  const { path, query } = useRoute();
  const trials = useMemo(() => unpack(data), [data]);
  const lists = useMemo(() => Object.fromEntries(FILTERS.map(({ key }) => [key, options(data, trials, key)])), [data, trials]);
  const filters = useMemo(() => readFilters(query), [query]);
  const power: Power = query.get("power") === "90" ? "90" : "80";
  const found = useMemo(() => match(trials, filters), [trials, filters]);
  const open = useMemo(() => available(trials, filters), [trials, filters]);
  const selected = found.find((t) => t.id === query.get("design")) ?? found[0];

  function go(next: Filters, change: { power?: Power; design?: string } = {}) {
    const set = Object.fromEntries(Object.entries(next).filter(([, v]) => v)) as Record<string, string>;
    replaceQuery(path, {
      ...(Object.keys(set).length ? set : { all: "1" }),
      ...((change.power ?? power) === "90" ? { power: "90" } : {}),
      ...(change.design ? { design: change.design } : {}),
    });
  }
  const set = (key: FilterKey, value: string) => go({ ...filters, [key]: value || undefined });

  return (
    <>
      <div className="panel">
        <header>
          <h3>Choose the assumptions</h3>
          <Evidence type="simulated" />
        </header>
        <div className="filters">
          {FILTERS.map(({ key, label }) => (
            <div className="field" key={key}>
              <label htmlFor={`f-${key}`}>{label}</label>
              <select id={`f-${key}`} value={filters[key] ?? ""} onChange={(event) => set(key, event.target.value)}>
                <option value="">Any</option>
                {filters[key] && !lists[key]!.some((o) => o.value === filters[key]) && (
                  <option value={filters[key]}>Unknown: {filters[key]}</option>
                )}
                {lists[key]!.map((option) => (
                  <option key={option.value} value={option.value} disabled={!open[key].has(option.value) && option.value !== filters[key]}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>
          ))}
          <div className="field">
            <label htmlFor="f-power">Target power</label>
            <select id="f-power" value={power} onChange={(event) => go(filters, { power: event.target.value as Power })}>
              <option value="80">80%</option>
              <option value="90">90%</option>
            </select>
          </div>
        </div>
        <div className="row">
          <button type="button" className="button" onClick={() => replaceQuery(path, {})}>
            Back to the base case
          </button>
          <button type="button" className="button" onClick={() => go({})}>
            Show all {count(trials.length)} designs
          </button>
        </div>
        <p className="small soft">
          Only designs that were simulated can be chosen. A grayed-out option has no design with the other choices. Nothing
          is estimated between them.
        </p>
      </div>
      <p className="hidden" role="status">
        {count(found.length)} designs match
      </p>
      {selected ? (
        <>
          <Results key={JSON.stringify(filters)} found={found} filters={filters} power={power} data={data} selected={selected} onSelect={(id) => go(filters, { design: id })} />
          <Detail t={selected} power={power} data={data} />
        </>
      ) : (
        <Notice tone="warn">
          <div className="stack" data-empty>
            <p>
              <strong>This combination was not simulated.</strong> There is no result for it, and the site does not estimate
              one from its neighbors. Set one of the choices to “Any”, or go back to the base case.
            </p>
            <p>
              <button type="button" className="button" onClick={() => replaceQuery(path, {})}>
                Back to the base case
              </button>
            </p>
          </div>
        </Notice>
      )}
    </>
  );
}

const METHOD: Record<string, string> = {
  mixed: "Mixed model",
  two_stage: "Two-stage slopes",
  leaving_adjusted: "Two-stage slopes adjusted for leaving time (exploratory)",
  inverse_probability: "Slopes weighted by the chance of leaving",
};

function Stress({ data }: { data: StressData }) {
  const plain = data.dropout.filter((r) => r.delta_control === null && r.delta_treated === null && METHOD[r.method]);
  const order = Object.keys(data.patterns);
  const rows = [...plain].sort((a, b) => order.indexOf(a.pattern) - order.indexOf(b.pattern));
  const [low, high] = data.band;
  const word = { inflated: "Too many false positives", "too low": "Too few", "within band": "Near 5%" };
  return (
    <Panel
      title="How each analysis handles dropout"
      evidence="simulated"
      sources={data.sources}
      table={{
        name: "dropout_stress_test",
        caption: "Share of trials that declare an inactive treatment effective",
        columns: ["Method", "Dropout", "False positives (95% interval)", "Simulated trials", "Verdict", "Bias with a 30% effect", "Coverage with a 30% effect"],
        kinds: ["text", "text", "number", "number", "text", "number", "number"],
        rows: rows.map((r) => [
          METHOD[r.method],
          data.patterns[r.pattern],
          `${percent(r.false_positives)} (${percent(r.low)} to ${percent(r.high)})`,
          count(r.replicates),
          word[r.verdict],
          `${num(r.bias_percent, 0, true)}%`,
          percent(r.coverage),
        ]),
        raw: { columns: Object.keys(rows[0]!), rows: rows.map((r) => Object.values(r)) },
      }}
    >
      <Legend
        items={[
          { label: `Inside ${percent(low)} to ${percent(high)}`, tone: "quiet", hollow: true },
          { label: "Too many false positives", tone: "second", hollow: true, shape: "square" },
          { label: "Target, 5%", line: true },
        ]}
      />
      <IntervalChart
        description="False-positive rate of each analysis under nine dropout patterns."
        hollow
        rows={rows.map(
          (r): IntervalRow => ({
            key: r.pattern + r.method,
            group: data.patterns[r.pattern],
            label: METHOD[r.method],
            estimate: r.false_positives,
            low: r.low,
            high: r.high,
            text: `${percent(r.false_positives)}${r.verdict === "inflated" ? ", too many" : r.verdict === "too low" ? ", too few" : ""}`,
            detail: `${count(r.replicates)} trials without an effect. With a 30% effect the estimate is off by ${num(r.bias_percent, 0, true)}%.`,
            tone: r.verdict === "inflated" ? "second" : "quiet",
            shape: r.verdict === "inflated" ? "square" : "circle",
          }),
        )}
        unit="Share of trials that declare an inactive treatment effective"
        mark={0.05}
        domain={[0, 0.5]}
        labelWidth="19rem"
        tickFormat={(v) => percent(v, 0)}
        valueWidth="8.5rem"
      />
      <p>
        No method is safe in every pattern, and real data cannot show which pattern holds. In a pattern where a method has too
        many false positives, its apparent power is not an advantage.
      </p>
    </Panel>
  );
}

function Correction({ data }: { data: StressData }) {
  const rows = data.correction.filter((r) => r.fraction < 1);
  return (
    <Panel
      title="Correction: the screening count"
      evidence="simulated"
      sources={data.sources}
      table={{
        name: "screening_correction",
        caption: "80% power, mixed model, 30% slower loss. The superseded count is shown for the record only.",
        columns: ["Selection", "Share", "Randomized", "Screened", "All exams, corrected", "Exams against no enrichment, corrected", "All exams, superseded", "Exams against no enrichment, superseded"],
        kinds: ["text", "number", "number", "number", "number", "number", "number", "number"],
        rows: rows.map((r) => [
          data.strategies[r.strategy],
          percent(r.fraction, 0),
          count(r.patients_randomised),
          count(r.patients_screened),
          count(r.total_two_fields),
          num(r.ratio_two_fields, 2),
          count(r.total_one_field),
          num(r.ratio_one_field, 2),
        ]),
        raw: { columns: Object.keys(rows[0]!), rows: rows.map((r) => Object.values(r)) },
      }}
    >
      <p>
        The first version of Phase 6B counted one screening field per person. The risk score it uses averages two fields, so
        screening was too cheap. The error was found after the results were seen, and the count was corrected. The original
        numbers are superseded: they suggested a saving of <Claim id="x_wrong" /> in exams with the weak score that is not
        there. Everything else on this page uses the corrected count of two fields.
      </p>
    </Panel>
  );
}

export default function Trials() {
  const data = useData("trials");
  const stress = useData("trial_stress");
  return (
    <Page
      name="Trial explorer"
      title="Simulated trials of an invented treatment"
      lead={
        <>
          <p>
            How many patients would a trial need if a treatment slowed vision loss by a given amount? The answer depends on
            noise, visits, selection, dropout and the analysis. Each design here was simulated thousands of times.
          </p>
          <Notice tone="warn">
            <p>
              <strong>Every treatment effect on this page is hypothetical.</strong> No treatment was studied. The sizes
              compare designs under stated assumptions. They are not enrollment recommendations.
            </p>
          </Notice>
        </>
      }
    >
      <Section title="Find a design">
        {data.data ? <Explorer data={data.data} /> : <Loading failed={data.failed} what="simulated designs" />}
      </Section>
      <Section
        title="What the simulations say about selection"
        intro={<Evidence type="simulated" />}
      >
        <ul className="points text">
          <li>
            <strong>Fewer patients, not fewer exams.</strong> Without selection the trial needs <Claim id="e_plain" />{" "}
            patients. Selecting the best 50% on the weak score needs <Claim id="e_w50" /> patients but{" "}
            <Claim id="x_w50" /> times the exams. The best 25% needs <Claim id="e_w25" /> and <Claim id="x_w25" /> times.
          </li>
          <li>
            <strong>If the score is worthless, the cost is high.</strong> The protected test did not show that baseline
            factors predict loss. With an uninformative score the best 25% needs <Claim id="e_n25" /> patients and{" "}
            <Claim id="x_n25" /> times the exams.
          </li>
          <li>
            <strong>If everyone benefits equally, selection hurts.</strong> The trial then grows from{" "}
            <Claim id="e_const_none" /> to <Claim id="e_const" /> patients.
          </li>
          <li>
            <strong>Visit timing helps.</strong> With exams clustered at the start and the end, a trial needs{" "}
            <Claim id="sched_ratio" /> times the patients in the base case.
          </li>
        </ul>
      </Section>
      <Section title="Where the analyses fail">
        {stress.data ? (
          <>
            <Stress data={stress.data} />
            <Correction data={stress.data} />
          </>
        ) : (
          <Loading failed={stress.failed} what="stress tests" />
        )}
      </Section>
    </Page>
  );
}
