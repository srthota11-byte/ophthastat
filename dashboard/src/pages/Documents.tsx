import { useEffect, useRef } from "react";
import { DataTable } from "../components/DataTable";
import { Loading, Notice, Page, Section } from "../components/Page";
import { documentUrl } from "../config";
import { useData, type DocumentEntry } from "../lib/data";
import { bytes } from "../lib/format";
import { useRoute } from "../router";

const FORMAT: Record<string, string> = { pdf: "PDF", html: "Web page", md: "Markdown" };
const format = (path: string) => FORMAT[path.split(".").pop()!] ?? "File";

function Entry({ entry, wanted }: { entry: DocumentEntry; wanted: boolean }) {
  const box = useRef<HTMLElement>(null);
  useEffect(() => {
    if (wanted) box.current?.scrollIntoView?.({ block: "center" });
  }, [wanted]);
  return (
    <article className="panel" ref={box} style={wanted ? { borderColor: "var(--accent)", borderWidth: 2 } : undefined}>
      <header>
        <h3>{entry.title}</h3>
        <p>{entry.purpose}</p>
      </header>
      <ul className="plain row">
        {entry.files.map((file) => {
          const url = documentUrl(file.path);
          const text = `${format(file.path)}, ${bytes(file.bytes)}`;
          return (
            <li key={file.path}>
              {url ? (
                <a href={url}>
                  {text}
                  <span className="hidden"> of {entry.title}</span>
                </a>
              ) : (
                <span className="soft">{text}</span>
              )}
            </li>
          );
        })}
      </ul>
    </article>
  );
}

export default function Documents() {
  const { data, failed } = useData("documents");
  const wanted = useRoute().query.get("open");
  const groups = [...new Set(data?.documents.map((d) => d.group))];
  const linked = documentUrl("x") !== null;
  return (
    <Page
      name="Documents"
      title="Documents of the study"
      lead={<p>
          The report, its supplement, the audits and the report of every phase. Start with the two-page brief. None of
          them has been peer reviewed.
        </p>}
    >
      {!linked && (
        <Notice>
          <p>
            <strong>This copy of the site has no document links.</strong> It lists what exists. The published site links to
            each file.
          </p>
        </Notice>
      )}
      {data ? (
        <>
          {groups.map((group) => (
            <Section key={group} title={group}>
              <div className="two">
                {data.documents
                  .filter((d) => d.group === group)
                  .map((d) => (
                    <Entry key={d.id} entry={d} wanted={d.id === wanted} />
                  ))}
              </div>
            </Section>
          ))}
          <details>
            <summary>Checksums of all files</summary>
            <DataTable
              caption="SHA-256 of each file when this index was made"
              columns={["File", "SHA-256"]}
              kinds={["path", "path"]}
              rows={data.documents.flatMap((d) => d.files.map((f) => [f.path, f.sha256]))}
            />
          </details>
        </>
      ) : (
        <Loading failed={failed} what="document index" />
      )}
    </Page>
  );
}
