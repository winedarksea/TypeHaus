"""Every engine route is proxied by the Vite dev server and never cached by the service worker."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_engine_routes_reach_the_engine() -> None:
    server = ROOT / "packages/engine/src/typehaus/server"
    source = "\n".join(p.read_text() for p in server.glob("*.py"))
    verbs = "get|post|put|delete|patch|websocket"
    routes = set(re.findall(rf'@app\.(?:{verbs})\(\s*"(/[^"/{{]+)', source))
    assert "/review" in routes

    proxied = re.findall(r'^\s+"(/[^"]+)":', (ROOT / "ui/vite.config.ts").read_text(), re.M)
    assert not {r for r in routes if not any(r.startswith(p) for p in proxied)}

    worker = (ROOT / "ui/public/sw.js").read_text()
    uncached = re.findall(r'"(/[^"]+)"', worker.split("API_PREFIXES = [")[1].split("]")[0])
    assert routes <= set(uncached)
