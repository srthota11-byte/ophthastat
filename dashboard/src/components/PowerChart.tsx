import { AxisBottom, AxisLeft } from "@visx/axis";
import { scaleLinear } from "@visx/scale";
import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import type { PowerPoint } from "../lib/explorer";
import { count, interval, percent } from "../lib/format";

const HEIGHT = 280;
const M = { top: 12, right: 20, bottom: 54, left: 52 };

/** Simulated power at the sizes that were simulated. The points are not joined, because nothing was simulated between them. */
export function PowerChart({ points, target }: { points: PowerPoint[]; target: number }) {
  const box = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(640);
  const [active, setActive] = useState<number | null>(null);
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) => entry && setWidth(Math.max(260, entry.contentRect.width)));
    observer.observe(box.current!);
    return () => observer.disconnect();
  }, []);
  const sizes = points.map((p) => p.per_arm);
  const x = scaleLinear<number>({ domain: [0, Math.max(...sizes) * 1.04], range: [M.left, width - M.right] });
  const y = scaleLinear<number>({ domain: [0, 1], range: [HEIGHT - M.bottom, M.top] });
  const label = { fill: "var(--soft)", fontSize: 14, fontFamily: "var(--sans)" };
  const say = (p: PowerPoint) =>
    `${count(p.per_arm)} per arm: power ${percent(p.power)} (${interval(100 * p.low, 100 * p.high, 1)}%), ${count(p.replicates)} simulated trials`;

  function onKey(event: KeyboardEvent) {
    const move = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (event.key === "Escape") setActive(null);
    if (!move) return;
    event.preventDefault();
    setActive((now) => (now === null ? 0 : Math.min(points.length - 1, Math.max(0, now + move))));
  }

  return (
    <div
      ref={box}
      style={{ position: "relative" }}
      role="group"
      tabIndex={0}
      aria-label={`Simulated power at ${points.length} trial sizes, from ${percent(points[0]!.power)} with ${count(sizes[0]!)} per arm to ${percent(points.at(-1)!.power)} with ${count(sizes.at(-1)!)} per arm. Use the left and right arrow keys to read the points.`}
      onKeyDown={onKey}
      onBlur={() => setActive(null)}
      onPointerLeave={() => setActive(null)}
    >
      <svg width={width} height={HEIGHT} aria-hidden="true" style={{ display: "block" }}>
        {[0, 0.2, 0.4, 0.6, 0.8, 1].map((v) => (
          <line key={v} x1={M.left} x2={width - M.right} y1={y(v)} y2={y(v)} stroke="var(--rule)" />
        ))}
        <line x1={M.left} x2={width - M.right} y1={y(target)} y2={y(target)} stroke="var(--text)" strokeWidth="2" strokeDasharray="6 4" />
        {points.map((p, i) => (
          <g key={p.per_arm} stroke="var(--series-2)" strokeWidth="2">
            <line x1={x(p.per_arm)} x2={x(p.per_arm)} y1={y(p.low)} y2={y(p.high)} />
            <circle cx={x(p.per_arm)} cy={y(p.power)} r={active === i ? 7 : 5} fill="var(--panel)" />
            <rect
              x={x(p.per_arm) - 12}
              y={M.top}
              width="24"
              height={HEIGHT - M.top - M.bottom}
              fill="transparent"
              stroke="none"
              onPointerEnter={() => setActive(i)}
              onPointerDown={() => setActive(i)}
            />
          </g>
        ))}
        <AxisLeft
          scale={y}
          left={M.left}
          tickValues={[0, 0.2, 0.4, 0.6, 0.8, 1]}
          tickFormat={(v) => percent(Number(v), 0)}
          hideTicks
          hideAxisLine
          tickLabelProps={{ ...label, textAnchor: "end", dx: -6, dy: 5 }}
        />
        <AxisBottom
          scale={x}
          top={HEIGHT - M.bottom}
          numTicks={width < 480 ? 4 : 7}
          tickFormat={(v) => count(Number(v))}
          stroke="var(--edge)"
          tickStroke="var(--edge)"
          tickLabelProps={{ ...label, textAnchor: "middle" }}
          label="Patients per arm"
          labelProps={{ ...label, textAnchor: "middle" }}
          labelOffset={8}
        />
      </svg>
      {active !== null && points[active] && (
        <div className="tip" style={{ top: 8, left: Math.min(x(points[active].per_arm) + 12, width - 250), maxWidth: 240 }}>
          {say(points[active])}
        </div>
      )}
      <div className="hidden" aria-live="polite">
        {active !== null && points[active] ? say(points[active]) : ""}
      </div>
    </div>
  );
}
