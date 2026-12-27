import { Component, lazy, Suspense, useState, type ReactNode } from "react";
import { ClaimsProvider } from "./components/Claim";
import { Loading, Notice, Page } from "./components/Page";
import { isReleased, REPOSITORY } from "./config";
import { useData } from "./lib/data";
import Overview from "./pages/Overview";
import { href, useRoute } from "./router";

export const PAGES = [
  { path: "/", name: "Overview", view: Overview },
  { path: "/forecasting", name: "Forecasting", view: lazy(() => import("./pages/Forecasting")) },
  { path: "/biomarker", name: "Retinal biomarker", view: lazy(() => import("./pages/Biomarker")) },
  { path: "/trials", name: "Trial explorer", view: lazy(() => import("./pages/Trials")) },
  { path: "/robustness", name: "Robustness", view: lazy(() => import("./pages/Robustness")) },
  { path: "/methods", name: "Methods", view: lazy(() => import("./pages/Methods")) },
  { path: "/documents", name: "Documents", view: lazy(() => import("./pages/Documents")) },
];

type Theme = "system" | "light" | "dark";

function ThemePicker() {
  const [theme, setTheme] = useState<Theme>(() => (document.documentElement.dataset.theme as Theme) ?? "system");
  function choose(next: Theme) {
    setTheme(next);
    if (next === "system") delete document.documentElement.dataset.theme;
    else document.documentElement.dataset.theme = next;
    try {
      if (next === "system") localStorage.removeItem("theme");
      else localStorage.setItem("theme", next);
    } catch {
      // Without storage the choice lasts until the page is closed.
    }
  }
  return (
    <label className="theme">
      Colors
      <select value={theme} onChange={(event) => choose(event.target.value as Theme)}>
        <option value="system">Same as this device</option>
        <option value="light">Light</option>
        <option value="dark">Dark</option>
      </select>
    </label>
  );
}

function Navigation({ path }: { path: string }) {
  const [open, setOpen] = useState(false);
  return (
    <header className="nav" data-open={open} onKeyDown={(event) => event.key === "Escape" && setOpen(false)}>
      <div className="nav-bar">
        <a className="brand" href={href("/")} onClick={() => setOpen(false)}>
          OphthaStat
        </a>
        <button type="button" aria-expanded={open} aria-controls="menu" onClick={() => setOpen(!open)}>
          {open ? "Close menu" : "Menu"}
        </button>
      </div>
      <div className="nav-body" id="menu">
        <nav aria-label="Pages">
          <ul>
            {PAGES.map((page) => (
              <li key={page.path}>
                <a
                  href={href(page.path)}
                  aria-current={page.path === path ? "page" : undefined}
                  onClick={() => setOpen(false)}
                >
                  {page.name}
                </a>
              </li>
            ))}
          </ul>
        </nav>
        <div className="nav-end">
          <ThemePicker />
          <p className="nav-note">For research only. Not for diagnosis, treatment or predictions about a person.</p>
        </div>
      </div>
    </header>
  );
}

class Guard extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <Notice tone="warn">
        <p>
          <strong>This page could not be shown.</strong> Reload it, or choose another page from the menu.
        </p>
      </Notice>
    );
  }
}

function NotFound() {
  return (
    <Page title="There is no page at this address" name="Not found" lead={<p>Choose a page from the menu.</p>}>
      <p>
        <a href={href("/")}>Go to the overview</a>
      </p>
    </Page>
  );
}

export default function App() {
  const { path } = useRoute();
  const claims = useData("claims");
  const View = PAGES.find((page) => page.path === path)?.view ?? NotFound;
  return (
    <>
      <a
        className="skip"
        href="#main"
        onClick={(event) => {
          event.preventDefault(); // the address after # names the page
          document.getElementById("main")?.focus();
        }}
      >
        Skip to the content
      </a>
      <div className="frame">
        <Navigation path={path} />
        <main id="main" tabIndex={-1}>
          <Guard key={path}>
            {claims.data ? (
              <ClaimsProvider claims={claims.data.claims}>
                <Suspense fallback={<Loading failed={false} what="page" />}>
                  <View />
                </Suspense>
              </ClaimsProvider>
            ) : (
              <Loading failed={claims.failed} what="results" />
            )}
          </Guard>
          <footer className="site-foot stack">
            <p>
              OphthaStat is an independent research project by Suhas Thota, an undergraduate student at UC San Diego. No
              university, company, hospital or data provider sponsored, supervised or endorsed it. The analysis has not
              been peer reviewed, and it was not registered outside the project.
            </p>
            <ul className="plain row">
              {isReleased() && (
                <li>
                  <a href={REPOSITORY}>Code and results on GitHub</a>
                </li>
              )}
              <li>
                <a href="./licenses.txt">Licenses of the software and fonts on this site</a>
              </li>
            </ul>
          </footer>
        </main>
      </div>
    </>
  );
}
