import type { ReactNode } from "react";

export type Kind = "text" | "number" | "path";

type Props = { caption: string; columns: string[]; kinds?: Kind[]; rows: ReactNode[][] };

/** A plain table. The first column names the row. It scrolls inside its own box on small screens. */
export function DataTable({ caption, columns, kinds = [], rows }: Props) {
  const css = (i: number) => (kinds[i] === "number" ? "n" : kinds[i] === "path" ? "path" : undefined);
  return (
    <div className="table-wrap" data-long={rows.length > 20} tabIndex={0} role="region" aria-label={caption}>
      <table>
        <caption>{caption}</caption>
        <thead>
          <tr>
            {columns.map((column, i) => (
              <th key={i} scope="col" className={css(i)}>
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, r) => (
            <tr key={r}>
              {row.map((cell, i) =>
                i === 0 ? (
                  <th key={i} scope="row">
                    {cell}
                  </th>
                ) : (
                  <td key={i} className={css(i)}>
                    {cell}
                  </td>
                ),
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
