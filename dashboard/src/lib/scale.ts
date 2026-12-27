import { scaleLinear } from "@visx/scale";

export type Axis = { at: (value: number) => number; ticks: number[]; digits: number };

/** A linear axis in percent of the track, with room at both ends. */
export function makeAxis(values: number[], count = 5, fixed?: [number, number]): Axis {
  const low = fixed ? fixed[0] : Math.min(...values);
  const high = fixed ? fixed[1] : Math.max(...values);
  const room = fixed ? 0 : (high - low || 1) * 0.05;
  const scale = scaleLinear<number>({ domain: [low - room, high + room], range: [0, 100] });
  const ticks = scale.ticks(count);
  const step = ticks.length > 1 ? Math.abs(ticks[1]! - ticks[0]!) : 1;
  return { at: (value) => scale(value), ticks, digits: Math.max(0, -Math.floor(Math.log10(step) + 1e-9)) };
}
