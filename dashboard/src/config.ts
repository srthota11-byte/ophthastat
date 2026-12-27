export const REPOSITORY = "https://github.com/srthota11-byte/ophthastat";

/**
 * Whether the site links to the study's documents.
 *
 * off       no links; names, sizes and checksums only. The default of `npm run build`.
 * local     links served by `npm run dev` on this computer only (see vite.config.ts).
 * released  `npm run build:release`. PDF and HTML files are copied into the site; the rest opens on GitHub.
 */
export type DocumentLinks = "off" | "local" | "released";

export const isReleased = (mode: string | undefined = import.meta.env.VITE_DOCUMENT_LINKS) => mode === "released";

export function documentUrl(path: string, mode: string | undefined = import.meta.env.VITE_DOCUMENT_LINKS): string | null {
  if (mode === "local") return `/documents/${path}`;
  if (mode !== "released") return null;
  return /\.(pdf|html)$/.test(path) ? `./documents/${path}` : `${REPOSITORY}/blob/main/${path}`;
}
