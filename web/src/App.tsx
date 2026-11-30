import { TopBar } from "./components/TopBar";
import { DEFAULT_HAND_ID, getHand, parseChoice } from "./lib/hand";
import { href, useLocation } from "./lib/router";
import { HandScreen } from "./routes/HandScreen";

export function App() {
  const { path, query } = useLocation();

  let body;
  const replay = path.match(/^\/h\/([^/]+)\/?$/);
  if (path === "/" || path === "") {
    body = <HandScreen hand={getHand(DEFAULT_HAND_ID)!} choice={null} />;
  } else if (replay && getHand(replay[1])) {
    body = <HandScreen hand={getHand(replay[1])!} choice={parseChoice(query.get("a"))} />;
  } else {
    body = (
      <main id="main" className="page">
        <p className="micro">Not found</p>
        <h1 className="headline">There's no hand at this address.</h1>
        <p className="body">
          <a href={href("/")}>Play the river against my bot</a>
        </p>
      </main>
    );
  }

  return (
    <>
      <a className="skip" href="#main">
        Skip to content
      </a>
      <TopBar />
      {body}
    </>
  );
}
