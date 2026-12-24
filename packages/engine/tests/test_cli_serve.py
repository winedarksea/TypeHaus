"""``haus serve`` before the server is up: is the editor stale, which port, already running?"""

from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
from _helpers import HOUSE_IGNORE, HOUSES
from typer.testing import CliRunner

from typehaus.cli import ui_build
from typehaus.cli.app import app
from typehaus.cli.serve_ports import PortBusy, claim


@pytest.fixture
def checkout_ui(tmp_path: Path) -> Path:
    """A built editor, every source older than the bundle."""
    ui = tmp_path / "ui"
    (ui / "src" / "state").mkdir(parents=True)
    (ui / "dist").mkdir()
    (ui / "package.json").write_text('{"name": "typehaus-ui"}')
    (ui / "src" / "state" / "store.ts").write_text("")
    (ui / "dist" / "build-info.json").write_text('{"standalone": false}')
    (ui / "dist" / "index.html").write_text("old editor")
    for path in ui.rglob("*"):
        os.utime(path, (1000, 1000))
    os.utime(ui / "dist" / "index.html", (2000, 2000))
    return ui


def test_bundle_is_stale_when_a_source_moves_or_the_site_built_it(checkout_ui: Path) -> None:
    assert not ui_build.is_stale(checkout_ui)
    # A deleted file shows only in its folder's time.
    os.utime(checkout_ui / "src" / "state", (3000, 3000))
    assert ui_build.is_stale(checkout_ui)
    os.utime(checkout_ui / "src" / "state", (1000, 1000))
    (checkout_ui / "dist" / "build-info.json").write_text('{"standalone": true}')
    assert ui_build.is_stale(checkout_ui)


def test_a_failed_build_keeps_the_old_editor_and_says_why(checkout_ui: Path) -> None:
    os.utime(checkout_ui / "package.json", (3000, 3000))
    bundle = ui_build.current_bundle(checkout_ui, allow_build=True)  # no node_modules
    assert bundle.dist == checkout_ui / "dist"
    assert "npm ci" in bundle.error
    assert ui_build.current_bundle(checkout_ui, allow_build=False).error is None


def test_a_busy_port_is_stepped_over_unless_it_was_asked_for() -> None:
    with socket.create_server(("127.0.0.1", 0)) as taken:
        port = taken.getsockname()[1]
        with claim("127.0.0.1", range(port, port + 20)) as sock:
            assert port < sock.getsockname()[1] < port + 20
        with pytest.raises(PortBusy, match=str(port)):
            claim("127.0.0.1", [port])


@pytest.mark.parametrize("stale, code, says", [(False, 0, "already serving"), (True, 1, "pid 42")])
def test_a_house_already_served_is_not_served_twice(tmp_path: Path, stale, code, says) -> None:
    (tmp_path / "plan").mkdir()
    project = {"house_dir": str(tmp_path.resolve()), "pid": 42, "engine": {"stale": stale},
               "url": "http://127.0.0.1:9/", "dev": False}

    class Project(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802 - the http.server hook
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(project).encode())

        def log_message(self, *_args) -> None:
            pass

    with HTTPServer(("127.0.0.1", 0), Project) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        result = CliRunner().invoke(
            app, ["serve", str(tmp_path), "--port", str(server.server_port)])
        server.shutdown()
    assert result.exit_code == code, result.output
    assert says in result.output and "http://127.0.0.1:9/" in result.output


def test_a_folder_that_is_no_house_exits_2(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["serve", str(tmp_path)])
    assert result.exit_code == 2 and "plan/" in result.output


@pytest.mark.skipif(os.name != "posix", reason="execv keeps the pid only on POSIX")
def test_restart_replaces_the_process_on_the_same_port(tmp_path: Path) -> None:
    """The whole loop once: ready line, POST /restart, ready again at the same address."""
    import http.client

    pytest.importorskip("uvicorn")
    house = Path(shutil.copytree(HOUSES / "empty", tmp_path / "empty", ignore=HOUSE_IGNORE))
    process = subprocess.Popen(
        [sys.executable, "-m", "typehaus.cli.app", "serve", str(house), "--port",
         str(_free_port()), "--no-ui"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    lines: list[str] = []
    threading.Thread(target=lambda: lines.extend(process.stdout), daemon=True).start()

    def ready_url(count: int) -> str:
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline and process.poll() is None:
            ready = [line for line in list(lines) if line.startswith("HAUS_READY ")]
            if len(ready) == count:
                assert ready[-1].rstrip().endswith("model=ok")
                return re.search(r"url=(\S+)", ready[-1]).group(1)
            time.sleep(0.05)
        raise AssertionError(f"no ready line {count}: {lines}")

    try:
        url = ready_url(1)
        connection = http.client.HTTPConnection(url.split("/")[2], timeout=60)
        connection.request("POST", "/restart")
        assert connection.getresponse().status == 202
        connection.close()
        assert ready_url(2) == url
    finally:
        process.terminate()
        assert process.wait(20) == 128 + 15


def _free_port() -> int:
    with socket.create_server(("127.0.0.1", 0)) as sock:
        return sock.getsockname()[1]
