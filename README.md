# Hand History

A portfolio you play: you face one poker river decision against my bot, call or fold, and then see the range it put you on, which of your earlier actions narrowed it, and the exact bluff frequency at which its decision flips.
A later page scores the bot's confidence against every hand visitors have actually played, and lists where it is still wrong.

Live: https://isaac3176.github.io/Isaac_portfolio/

Spec: [BUILD.md](BUILD.md) (what to build, in order) · [DESIGN.md](DESIGN.md) (how it should look and read).

## Run it

```sh
# Engine (Python 3.12): tests, then regenerate the web fixtures
cd engine && python -m pip install -r requirements-dev.txt && python -m pytest -q && cd ..
python scripts/export_hand.py           # add --check to verify committed fixtures are current

# Web (Node 22+)
cd web && npm ci && npm test && npm run dev
```

The bot's policy is [engine/policies/river_v1.json](engine/policies/river_v1.json). It is hand-authored, not solver output; the engine computes every number on the site from it.

Deploys: every push to `main` runs CI and publishes `web/dist` to GitHub Pages. GitHub Pages has no SPA rewrites, so `/h/0001?a=call` is served through `web/public/404.html`, which redirects into the app (browsers follow it; the first response's status is 404).
