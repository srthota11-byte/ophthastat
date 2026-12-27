/** All rounding of the site happens here. Data files keep the precision of their source. */

const MINUS = "\u2212";

export function num(value: number | null | undefined, digits: number, signed = false): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "n/a";
  const text = Math.abs(value).toLocaleString("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
  const zero = Number(Math.abs(value).toFixed(digits)) === 0;
  // A value that rounds to zero keeps its minus sign only if something of it is left to see.
  if (value < 0 && !zero) return MINUS + text;
  return signed && value > 0 && !zero ? `+${text}` : text;
}

export const count = (value: number | null | undefined) => num(value, 0);

export const percent = (share: number | null | undefined, digits = 1) =>
  share === null || share === undefined ? "n/a" : `${num(100 * share, digits)}%`;

export function interval(low: number, high: number, digits: number, signed = false): string {
  return `${num(low, digits, signed)} to ${num(high, digits, signed)}`;
}

export function estimate(value: number, low: number, high: number, digits: number, signed = false): string {
  return `${num(value, digits, signed)} (${interval(low, high, digits, signed)})`;
}

export function pValue(p: number): string {
  return p < 0.0001 ? "< 0.0001" : num(p, 4);
}

export function bytes(size: number): string {
  if (size < 1000) return `${size} B`;
  return size < 1e6 ? `${num(size / 1e3, 0)} kB` : `${num(size / 1e6, 1)} MB`;
}
