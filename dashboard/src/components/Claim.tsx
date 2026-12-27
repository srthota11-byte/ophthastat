import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { Claims } from "../lib/data";
import { DataTable } from "./DataTable";

type Register = (id: string) => () => void;
const ClaimsContext = createContext<Claims["claims"] | null>(null);
const RegisterContext = createContext<Register>(() => () => {});
const UsedContext = createContext<string[]>([]);

/** Holds the verified values and collects which of them the open page quotes. */
export function ClaimsProvider({ claims, children }: { claims: Claims["claims"]; children: ReactNode }) {
  const [counts, setCounts] = useState<Record<string, number>>({});
  const register = useMemo<Register>(
    () => (id) => {
      const change = (by: number) => setCounts((now) => ({ ...now, [id]: (now[id] ?? 0) + by }));
      change(1);
      return () => change(-1);
    },
    [],
  );
  const used = useMemo(() => Object.keys(counts).filter((id) => counts[id]! > 0).sort(), [counts]);
  return (
    <ClaimsContext value={claims}>
      <RegisterContext value={register}>
        <UsedContext value={used}>{children}</UsedContext>
      </RegisterContext>
    </ClaimsContext>
  );
}

/** A number inside a sentence. It comes from the claim register, never from this code. */
export function Claim({ id }: { id: string }) {
  const claims = useContext(ClaimsContext);
  const register = useContext(RegisterContext);
  useEffect(() => register(id), [id, register]);
  const claim = claims?.[id];
  if (!claim) throw new Error(`Unknown claim: ${id}`);
  return (
    <span data-claim={id} title={`${claim.statement}. Source: ${claim.source}`}>
      {claim.value}
    </span>
  );
}

/** Where the numbers in the sentences of this page come from. */
export function ClaimSources() {
  const claims = useContext(ClaimsContext);
  const used = useContext(UsedContext);
  const [open, setOpen] = useState(false);
  if (!claims || !used.length) return null;
  return (
    <details onToggle={(event) => setOpen(event.currentTarget.open)}>
      <summary>{used.length === 1 ? "Source of the number" : `Sources of the ${used.length} numbers`} quoted in the text of this page</summary>
      {open && (
        <DataTable
          caption="Each value was checked against its source file before it was published here."
          columns={["Claim", "Value", "Source file", "Selection"]}
          kinds={["text", "text", "path", "text"]}
          rows={used.map((id) => {
            const claim = claims[id]!;
            return [claim.statement, claim.value, claim.source, claim.selection];
          })}
        />
      )}
    </details>
  );
}
