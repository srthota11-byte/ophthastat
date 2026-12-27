import type { ReactNode } from "react";
import { documentUrl } from "../config";
import { href } from "../router";

/** Opens a study document if links are switched on. Otherwise it leads to the document index. */
export function DocumentLink({ id, children }: { id: string; children: ReactNode }) {
  const url = documentUrl(`${id}.${/FINAL_RESEARCH/.test(id) ? "pdf" : "md"}`);
  return <a href={url ?? href("/documents", { open: id })}>{children}</a>;
}
