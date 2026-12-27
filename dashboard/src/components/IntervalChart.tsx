import { useRef, useState, type CSSProperties, type KeyboardEvent, type ReactNode } from "react";
import { num } from "../lib/format";
import { makeAxis } from "../lib/scale";

export type Tone = "main" | "quiet" | "second" | "third";
const COLOR: Record<Tone, string> = {
  main: "var(--series-1)",
  quiet: "var(--quiet)",
  second: "var(--series-2)",
  third: "var(--series-3)",
};

export type IntervalRow = {
  key: string;
  group?: string;
  label: ReactNode;
  note?: string;
  estimate: number;
  low?: number;
  high?: number;
  /** The numbers as text, shown beside the track. */
  text: string;
  /** More about the row, shown on hover, touch or with the arrow keys. */
  detail: string;
  tone?: Tone;
  shape?: "circle" | "square";
};

type Props = {
  /** What the chart shows, for readers who cannot see it. */
  description: string;
  rows: IntervalRow[];
  unit: string;
  /** Invented data gets hollow points. */
  hollow?: boolean;
  zero?: boolean;
  mark?: number;
  domain?: [number, number];
  tickFormat?: (value: number, digits: number) => string;
  labelWidth?: string;
  valueWidth?: string;
};

export const color = (tone: Tone = "main") => ({ "--c": COLOR[tone] }) as CSSProperties;

/** Estimates with their intervals on one shared scale. Every number is also written out. */
export function IntervalChart(props: Props) {
  const { rows, unit, hollow, zero, mark, domain, description, labelWidth, valueWidth } = props;
  const [active, setActive] = useState<number | null>(null);
  const box = useRef<HTMLDivElement>(null);
  const values = rows.flatMap((r) => [r.estimate, r.low ?? r.estimate, r.high ?? r.estimate]);
  if (zero) values.push(0);
  if (mark !== undefined) values.push(mark);
  const axis = makeAxis(values, 5, domain);
  const tick = props.tickFormat ?? ((value: number, digits: number) => num(value, digits));

  function onKey(event: KeyboardEvent) {
    const move = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    if (event.key === "Escape") setActive(null);
    if (!move) return;
    event.preventDefault();
    setActive((now) => (now === null ? (move > 0 ? 0 : rows.length - 1) : (now + move + rows.length) % rows.length));
  }

  const style = { "--label": labelWidth, "--value": valueWidth } as CSSProperties;
  return (
    <div
      ref={box}
      className="ic"
      style={style}
      role="group"
      aria-label={`${description} Use the up and down arrow keys to read the rows.`}
      tabIndex={0}
      onKeyDown={onKey}
      onBlur={() => setActive(null)}
      onPointerLeave={() => setActive(null)}
    >
      {rows.map((row, i) => (
        <div key={row.key}>
          {row.group && row.group !== rows[i - 1]?.group && <div className="ic-group">{row.group}</div>}
          <div
            className="ic-row"
            data-active={active === i}
            onPointerEnter={() => setActive(i)}
            onPointerDown={() => setActive(i)}
          >
            <div className="ic-label">
              <span>
                {row.label}
                {row.note && <small>{row.note}</small>}
              </span>
            </div>
            <div className="ic-track" style={color(row.tone)} aria-hidden="true">
              {axis.ticks.map((t) => (
                <i key={t} className="ic-grid" style={{ left: `${axis.at(t)}%` }} />
              ))}
              {zero && <i className="ic-ref" style={{ left: `${axis.at(0)}%` }} />}
              {mark !== undefined && <i className="ic-mark" style={{ left: `${axis.at(mark)}%` }} />}
              {row.low !== undefined && row.high !== undefined && (
                <i
                  className="ic-line"
                  style={{ left: `${axis.at(row.low)}%`, width: `${axis.at(row.high) - axis.at(row.low)}%` }}
                />
              )}
              <i
                className="ic-dot"
                data-hollow={hollow}
                data-shape={row.shape}
                style={{ left: `${axis.at(row.estimate)}%` }}
              />
            </div>
            <div className="ic-value">{row.text}</div>
            {active === i && (
              <div className="tip" style={{ top: "100%", left: "30%" }}>
                {row.detail}
              </div>
            )}
          </div>
        </div>
      ))}
      <div className="ic-axis" aria-hidden="true">
        <span />
        <div className="ic-ticks">
          {axis.ticks.map((t) => (
            <span key={t} style={{ left: `${axis.at(t)}%` }}>
              {tick(t, axis.digits)}
            </span>
          ))}
        </div>
        <span />
      </div>
      <div className="ic-unit">{unit}</div>
      <div className="hidden" aria-live="polite">
        {active !== null && rows[active] ? `${rows[active].text}. ${rows[active].detail}` : ""}
      </div>
    </div>
  );
}

export function Legend({ items }: { items: { label: string; tone?: Tone; hollow?: boolean; shape?: "square"; line?: boolean }[] }) {
  return (
    <div className="legend">
      {items.map((item) => (
        <span key={item.label}>
          {item.line ? (
            <i className="key-line" aria-hidden="true" />
          ) : (
            <i className="key-dot" data-hollow={item.hollow} data-shape={item.shape} style={color(item.tone)} aria-hidden="true" />
          )}
          {item.label}
        </span>
      ))}
    </div>
  );
}
