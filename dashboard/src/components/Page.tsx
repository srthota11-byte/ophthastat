import { useEffect, useRef, type ReactNode } from "react";
import { ClaimSources } from "./Claim";

/** One page: its title takes the focus after navigation, so screen readers announce it. */
export function Page({ title, name, lead, children }: { title: string; name: string; lead: ReactNode; children: ReactNode }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    document.title = name === "OphthaStat" ? name : `${name} | OphthaStat`;
    if (document.body.dataset.visited) {
      window.scrollTo(0, 0);
      heading.current?.focus({ preventScroll: true });
    }
    document.body.dataset.visited = "yes";
  }, [name]);
  return (
    <div className="page">
      <header className="lead">
        <h1 ref={heading} tabIndex={-1}>
          {title}
        </h1>
        {lead}
      </header>
      {children}
      <ClaimSources />
    </div>
  );
}

export function Section({ title, id, intro, children, divide }: { title: string; id?: string; intro?: ReactNode; children: ReactNode; divide?: boolean }) {
  return (
    <section className={divide ? "section divide" : "section"} id={id} aria-label={title}>
      <header>
        <h2>{title}</h2>
        {intro}
      </header>
      {children}
    </section>
  );
}

export function Notice({ tone, children }: { tone?: "warn"; children: ReactNode }) {
  return (
    <div className="notice" data-tone={tone}>
      {children}
    </div>
  );
}

/** Shown while a data file loads, or if it does not. */
export function Loading({ failed, what }: { failed: boolean; what: string }) {
  return failed ? (
    <Notice tone="warn">
      <p>
        <strong>The {what} did not load.</strong> Reload the page. If that does not help, the file is missing from this
        copy of the site.
      </p>
    </Notice>
  ) : (
    <p className="soft loading" role="status">
      Loading the {what}
    </p>
  );
}
