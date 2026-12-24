"""``haus serve --dev``: Vite, run beside the engine and stopped with it. Standard library only."""

from __future__ import annotations

import http.client
import os
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path

from typehaus.cli.ui_build import missing_tooling

# What `npm run dev` runs before Vite; only the in-browser engine needs their output.
_ASSET_SCRIPTS = ("scripts/build-pwa-assets.mjs", "scripts/build-house-asset.mjs")
# Vite exits when its stdin ends, but nothing reads stdin off a terminal. Reading it means the
# pipe closing with this process takes Vite along, even on a SIGKILL.
_READ_STDIN = "data:text/javascript,process.stdin.resume()"
_STOP_SECONDS = 5.0


class DevUiUnavailable(RuntimeError):
    """``--dev`` cannot run here; the message names the fix."""


class DevUi:
    def __init__(self, ui: Path, host: str, port: int, engine_url: str,
                 on_exit: Callable[[int], None]) -> None:
        missing = missing_tooling(ui)
        if missing is not None:
            raise DevUiUnavailable(missing)
        self._ui, self._host, self._port = ui, host, port
        self._env = {**os.environ, "HAUS_ENGINE": engine_url.rstrip("/")}
        self._env.pop("CI", None)  # under CI Vite ignores its stdin closing
        self._on_exit = on_exit
        self._vite: subprocess.Popen[str] | None = None
        self._stopping = False

    def start(self) -> None:
        for script in _ASSET_SCRIPTS:
            if self._spawn(["node", script]).wait() != 0:
                _say(f"{script} failed; the in-browser engine may be out of date")
        self._vite = self._spawn([
            "node", "--import", _READ_STDIN, "node_modules/vite/bin/vite.js",
            "--host", self._host, "--port", str(self._port), "--strictPort"])
        threading.Thread(target=self._watch_exit, name="haus-vite", daemon=True).start()

    def _spawn(self, command: list[str]) -> subprocess.Popen[str]:
        # Its own session, so a terminal's Ctrl-C reaches Vite only through stop().
        process = subprocess.Popen(
            command, cwd=self._ui, env=self._env, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
            errors="replace", start_new_session=os.name == "posix")
        threading.Thread(target=_relay, args=(process,), name="haus-ui-log", daemon=True).start()
        return process

    def _watch_exit(self) -> None:
        assert self._vite is not None
        code = self._vite.wait()
        if not self._stopping:
            self._on_exit(code)

    def wait_until_reachable(self, probe_host: str) -> bool:
        """Block until the page answers; False if Vite died instead."""
        assert self._vite is not None
        while self._vite.poll() is None and not self._stopping:
            connection = http.client.HTTPConnection(probe_host, self._port, timeout=5)
            try:
                connection.request("GET", "/")
                if connection.getresponse().status == 200:
                    return True
            except (OSError, http.client.HTTPException):
                pass
            finally:
                connection.close()
            time.sleep(0.1)
        return False

    def stop(self) -> None:
        self._stopping = True
        if self._vite is None or self._vite.poll() is not None:
            return
        self._vite.terminate()
        try:
            self._vite.wait(_STOP_SECONDS)
        except subprocess.TimeoutExpired:
            self._vite.kill()
            self._vite.wait()


def _relay(process: subprocess.Popen[str]) -> None:
    assert process.stdout is not None
    for line in process.stdout:
        if line.strip():
            _say(line.rstrip())


def _say(line: str) -> None:
    print(f"[ui] {line}", file=sys.stdout, flush=True)
