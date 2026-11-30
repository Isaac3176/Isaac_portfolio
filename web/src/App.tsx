import { TopBar } from "./components/TopBar";
import { useLocation } from "./lib/router";
import { Home } from "./routes/Home";

export function App() {
  const loc = useLocation();
  void loc;
  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <TopBar />
      <Home />
    </>
  );
}
