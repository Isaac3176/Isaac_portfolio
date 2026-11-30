import { href, navigate } from "../lib/router";

const LINKS = [
  { label: "Résumé", url: href("/resume.pdf") },
  { label: "GitHub", url: "https://github.com/Isaac3176" },
  { label: "LinkedIn", url: "https://www.linkedin.com/in/isaac-mulugeta/" },
  { label: "Email", url: "mailto:isaactesfalidet6@gmail.com" },
];

export function TopBar() {
  return (
    <header className="topbar">
      <a
        className="topbar-id"
        href={href("/")}
        onClick={(e) => {
          e.preventDefault();
          navigate("/");
        }}
      >
        <span className="topbar-name">Isaac Mulugeta</span>
        <span className="topbar-tag mono">BACKEND · ML</span>
      </a>
      <nav aria-label="Profile links">
        <ul className="topbar-links">
          {LINKS.map((l) => (
            <li key={l.label}>
              <a href={l.url} {...(l.url.startsWith("http") ? { target: "_blank", rel: "noopener" } : {})}>
                {l.label}
              </a>
            </li>
          ))}
        </ul>
      </nav>
    </header>
  );
}
