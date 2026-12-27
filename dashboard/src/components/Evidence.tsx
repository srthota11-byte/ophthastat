import { EVIDENCE, type EvidenceType } from "../lib/evidence";

/** What kind of evidence a section shows: a symbol and words. Filled is real patients, hollow is invented data. */
export function Evidence({ type }: { type: EvidenceType }) {
  const { label, real, meaning } = EVIDENCE[type];
  return (
    <span className="evidence" data-real={String(real)} data-evidence={type} title={meaning}>
      <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true">
        {real === null ? (
          <path d="M1 3.5h12M1 7h12M1 10.5h12" stroke="currentColor" strokeWidth="1.6" />
        ) : (
          <circle
            cx="7"
            cy="7"
            r="5"
            stroke="currentColor"
            strokeWidth="2"
            strokeDasharray={type === "simulated" ? "3 2.2" : undefined}
            fill={real ? "currentColor" : "none"}
          />
        )}
      </svg>
      {label}
    </span>
  );
}
