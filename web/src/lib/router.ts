import { useEffect, useState } from "react";

// Minimal client-side router. Two routes don't justify a dependency
// (BUILD.md §0 rule 6), and the replay URL must be a real path.

const BASE = import.meta.env.BASE_URL.replace(/\/$/, "");

export type Location = { path: string; query: URLSearchParams };

function read(): Location {
  const raw = window.location.pathname;
  const path = raw.startsWith(BASE) ? raw.slice(BASE.length) || "/" : raw;
  return { path, query: new URLSearchParams(window.location.search) };
}

export function href(pathAndQuery: string): string {
  return BASE + pathAndQuery;
}

export function navigate(pathAndQuery: string): void {
  window.history.pushState(null, "", href(pathAndQuery));
  window.dispatchEvent(new PopStateEvent("popstate"));
  window.scrollTo(0, 0);
}

export function useLocation(): Location {
  const [loc, setLoc] = useState(read);
  useEffect(() => {
    const onPop = () => setLoc(read());
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, []);
  return loc;
}
