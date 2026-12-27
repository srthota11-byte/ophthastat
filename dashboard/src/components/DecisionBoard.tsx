import type { Comparison, Confirmatory, Hypothesis } from "../lib/data";
import { count, estimate, pValue } from "../lib/format";
import { makeAxis } from "../lib/scale";
import { num } from "../lib/format";
import { color } from "./IntervalChart";
import { Evidence } from "./Evidence";

const QUESTION: Record<Hypothesis["hypothesis"], string> = {
  H1: "Does the mixed model forecast better than both simple methods?",
  H2: "Does allowing for a few fast progressors improve the forecast?",
  H3: "Do age and baseline field results predict later loss?",
};

export const COMPARATOR: Record<string, string> = {
  M0: "the mean of the eye's earlier exams (M0)",
  M1: "a separate line for each eye (M1)",
  M3: "the mixed model without skew (M3)",
  "development mean slope": "one average rate for everyone",
};

/** H3 was judged by R², H1 and H2 by the gain in forecast error. */
export function shown(hypothesis: Hypothesis["hypothesis"], c: Comparison) {
  return hypothesis === "H3"
    ? { value: c.r2!, low: c.r2_low!, high: c.r2_high! }
    : { value: c.gain, low: c.gain_low, high: c.gain_high };
}

function Gauge({ h, c, units }: { h: Hypothesis; c: Comparison; units: Confirmatory["units"] }) {
  const { value, low, high } = shown(h.hypothesis, c);
  const axis = makeAxis([0, h.threshold, low, high], 5);
  const what = h.hypothesis === "H3" ? "R² against" : "Gain over";
  const text = `${estimate(value, low, high, 3)}${h.hypothesis === "H3" ? "" : " dB"}`;
  return (
    <div className="gauge" data-gauge={`${h.hypothesis}-${c.comparator}`}>
      <div className="gauge-head">
        <span>
          {what} {COMPARATOR[c.comparator]}
        </span>
        <strong>{text}</strong>
      </div>
      <div
        className="ic-track"
        role="img"
        aria-label={`${what} ${COMPARATOR[c.comparator]}: ${text}. Useful size fixed in advance: ${h.threshold}. Unit: ${units[h.hypothesis]}.`}
        style={color(h.significant ? "main" : "quiet")}
      >
        {axis.ticks.map((t) => (
          <i key={t} className="ic-grid" style={{ left: `${axis.at(t)}%` }} />
        ))}
        <i className="ic-ref" style={{ left: `${axis.at(0)}%`, borderLeftWidth: 2 }} />
        <i className="ic-mark" style={{ left: `${axis.at(h.threshold)}%` }} />
        <i className="ic-line" style={{ left: `${axis.at(low)}%`, width: `${axis.at(high) - axis.at(low)}%` }} />
        <i className="ic-dot" style={{ left: `${axis.at(value)}%` }} />
      </div>
      <div className="ic-ticks ic-axis" style={{ display: "block" }} aria-hidden="true">
        {axis.ticks.map((t) => (
          <span key={t} style={{ left: `${axis.at(t)}%`, display: "block" }}>
            {num(t, axis.digits)}
          </span>
        ))}
      </div>
    </div>
  );
}

function VerdictMark({ yes }: { yes: boolean }) {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true">
      <circle cx="9" cy="9" r="7.5" fill={yes ? "var(--series-1)" : "none"} stroke={yes ? "var(--series-1)" : "var(--quiet)"} strokeWidth="2" />
      {yes ? (
        <path d="M5.2 9.3l2.6 2.6 5-5.4" fill="none" stroke="var(--panel)" strokeWidth="2" />
      ) : (
        <path d="M5.5 9h7" stroke="var(--quiet)" strokeWidth="2" />
      )}
    </svg>
  );
}

/** The three decisions of the one protected run. Each axis has its own unit, so the bars are not compared across rows. */
export function DecisionBoard({ data }: { data: Confirmatory }) {
  return (
    <div className="decisions">
      {data.hypotheses.map((h) => (
        <article className="decision" key={h.hypothesis} data-hypothesis={h.hypothesis}>
          <div className="decision-text">
            <h3>{QUESTION[h.hypothesis]}</h3>
            <p className="verdict">
              <VerdictMark yes={h.significant} />
              <span>
                {h.hypothesis}: {h.conclusion_text}
              </span>
            </p>
            <p className="small soft">
              Holm-adjusted p {pValue(h.p_holm)}. {count(h.comparisons[0]!.patients)} patients.
            </p>
          </div>
          <div className="decision-charts">
            {h.comparisons.map((c) => (
              <Gauge key={c.comparator} h={h} c={c} units={data.units} />
            ))}
          </div>
        </article>
      ))}
      <div className="decisions-foot stack">
        <div className="legend">
          <Evidence type="protected" />
          <span>
            <i className="key-line" aria-hidden="true" />
            Smallest useful size, fixed before the test
          </span>
        </div>
        <p className="small soft">
          Points are estimates and bars are 95% intervals. H1 is measured in mean absolute error, H2 in CRPS and H3 in R²,
          so each row has its own axis. “Not shown” means that the test did not find an improvement. It does not show that
          there is none.
        </p>
      </div>
    </div>
  );
}
