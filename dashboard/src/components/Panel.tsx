import { useState, type ReactNode } from "react";
import { download, toCsv, type Cell } from "../lib/csv";
import type { EvidenceType } from "../lib/evidence";
import { DataTable, type Kind } from "./DataTable";
import { Evidence } from "./Evidence";

export type PanelTable = {
  /** File name of the download, without its ending. */
  name: string;
  caption: string;
  columns: string[];
  kinds: Kind[];
  /** Cells as shown. */
  rows: ReactNode[][];
  /** The same table with the precision of the source. */
  raw: { columns: string[]; rows: Cell[][] };
};

type Props = {
  title: string;
  evidence: EvidenceType;
  sources: string[];
  table?: PanelTable;
  level?: 2 | 3;
  children: ReactNode;
};

/** A result with its evidence type, its numbers as a table, a download and its source files. */
export function Panel({ title, evidence, sources, table, level = 3, children }: Props) {
  const Heading = `h${level}` as "h2" | "h3";
  const [open, setOpen] = useState(false);
  return (
    <section className="panel" aria-label={title}>
      <header>
        <Heading>{title}</Heading>
        <Evidence type={evidence} />
      </header>
      {children}
      <footer className="panel-foot">
        {table && (
          <details onToggle={(event) => setOpen(event.currentTarget.open)}>
            <summary>Show as a table</summary>
            {open && (
              <DataTable caption={table.caption} columns={table.columns} kinds={table.kinds} rows={table.rows} />
            )}
          </details>
        )}
        {table && (
          <button
            type="button"
            className="link-button"
            onClick={() => download(`${table.name}.csv`, toCsv(table.raw.columns, table.raw.rows))}
          >
            Download CSV<span className="hidden"> of {title}</span>
          </button>
        )}
        <details>
          <summary>Source files</summary>
          <ul className="plain small soft">
            {sources.map((source) => (
              <li key={source} style={{ overflowWrap: "anywhere" }}>
                {source}
              </li>
            ))}
          </ul>
        </details>
      </footer>
    </section>
  );
}
