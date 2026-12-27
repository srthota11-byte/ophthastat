/**
 * Whether the site links to the study's documents.
 *
 * off       no links; names, sizes and checksums only. The default while the repository is private.
 * local     links served by `npm run dev` on this computer only (see vite.config.ts).
 * released  links to VITE_DOCUMENT_BASE_URL. Set only after a public release is authorised.
 */
export type DocumentLinks = "off" | "local" | "released";

export function documentUrl(
  path: string,
  mode: string | undefined = import.meta.env.VITE_DOCUMENT_LINKS,
  base: string | undefined = import.meta.env.VITE_DOCUMENT_BASE_URL,
): string | null {
  if (mode === "local") return `/documents/${path}`;
  if (mode === "released" && base?.startsWith("https://")) return `${base.replace(/\/$/, "")}/${path}`;
  return null;
}
