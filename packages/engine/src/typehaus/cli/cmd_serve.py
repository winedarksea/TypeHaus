"""`haus serve` — the one command that starts the app: engine, editor, and Vite under ``--dev``.

Port choice lives in ``serve_ports``, the editor bundle in ``ui_build``, Vite in ``dev_ui``.
"""

from __future__ import annotations

import contextlib
import os
import shlex
import signal
import socket
import subprocess
import sys
import threading
import webbrowser
from collections.abc import Callable
from pathlib import Path
from typing import Any

import typer

from typehaus.cli._shared import _resolve_house, app, console
from typehaus.cli.serve_ports import (
    API_PORT,
    DEV_PAGE_PORT,
    PortBusy,
    RunningServer,
    browser_host,
    claim,
    default_ports,
    find_running,
    page_url,
)
from typehaus.cli.ui_build import UiBundle, current_bundle, find_checkout_ui

# "<api port>,<page port>", set by a restart for the process that replaces this one.
_RESUME_ENV = "TYPEHAUS_SERVE_RESUME"
_RESUME_WAIT_SECONDS = 10.0
# An open tab's request must not hold a restart or a Ctrl-C forever.
_SHUTDOWN_SECONDS = 10


def packaged_ui_dist() -> Path | None:
    """The UI copy staged inside the installed package, or None if the wheel omitted it."""
    packaged = Path(__file__).resolve().parent.parent / "server" / "static"
    return packaged if (packaged / "index.html").is_file() else None


def _ui_bundle(ui_dir: Path | None, *, allow_build: bool) -> UiBundle:
    """``--ui-dir``, then ``TYPEHAUS_UI_DIST``, are used as they are. Otherwise a checkout's
    own bundle, rebuilt when stale, and only outside a checkout the packaged copy."""
    explicit = ui_dir or os.environ.get("TYPEHAUS_UI_DIST")
    if explicit:
        path = Path(explicit).resolve()
        if (path / "index.html").is_file():
            return UiBundle(path)
        return UiBundle(None, f"no index.html in {path}")
    checkout = find_checkout_ui()
    if checkout is not None:
        return current_bundle(checkout, allow_build=allow_build, announce=_say)
    packaged = packaged_ui_dist()
    return UiBundle(packaged, None if packaged else "this install carries no editor")


def _say(line: str) -> None:
    console.print(line, soft_wrap=True, markup=False, highlight=False)


def _fail(message: str, code: int) -> typer.Exit:
    console.print(message, style="red", soft_wrap=True, markup=False, highlight=False)
    return typer.Exit(code)


@app.command()
def serve(
    house: Path | None = typer.Argument(None),
    host: str = typer.Option("127.0.0.1"),
    port: int | None = typer.Option(
        None, envvar="PORT", help="The page's port. Default: the first free one from "
        f"{API_PORT} ({DEV_PAGE_PORT} with --dev). One named here is used or refused."),
    dev: bool = typer.Option(
        False, "--dev", help="For editing ui/src: also run Vite, with hot reload."),
    open_browser: bool = typer.Option(
        False, "--open", help="Open the app in a browser once it is up."),
    no_build: bool = typer.Option(
        False, "--no-build", help="Serve ui/dist as it is, even when ui/ is newer."),
    ui: bool | None = typer.Option(
        None, "--ui/--no-ui", help="Serve the editor at / (--no-ui: the API alone)."),
    ui_dir: Path | None = typer.Option(
        None, "--ui-dir", help="Serve this built editor instead; never builds."),
) -> None:
    """Start the app on a house: the engine, live reload, and the editor at one address.

    Rebuilds the editor first when ui/ changed. A house that does not load still opens, showing
    the error, and recovers on the next good save. Prints one HAUS_READY line once the page
    answers. Serving a house that is already up prints its address and exits."""
    try:
        import uvicorn  # noqa: F401
    except ImportError as exc:
        raise _fail("serve needs uvicorn: pip install 'typehaus[server]'", 2) from exc
    d = _resolve_house(house)
    if not (d / "plan").is_dir():
        raise _fail(f"{d} is not a house: it has no plan/ folder", 2)
    if dev and (ui is False or ui_dir is not None):
        raise _fail("--dev serves ui/src through Vite; drop --no-ui / --ui-dir", 2)

    resume = os.environ.pop(_RESUME_ENV, None)
    if resume is None:
        first_port = DEV_PAGE_PORT if dev else API_PORT
        ports = [port] if port is not None else default_ports(first_port)
        running = [s for s in find_running(d, host, ports) if s.dev or not dev]
        if running:
            _report_running(running[0], open_browser)
            return
        api_ports = default_ports(API_PORT) if dev else ports
        page_ports, wait = ports, 0.0
    else:
        api_ports, page_ports = ([int(p)] for p in resume.split(","))
        wait, open_browser = _RESUME_WAIT_SECONDS, False
    _exit_on_signals()
    try:
        # Held, not just checked: loading a house takes seconds and the port must still be ours.
        listener = claim(host, api_ports, wait_seconds=wait)
        api_port = page_port = listener.getsockname()[1]
        if dev:
            with claim(host, page_ports, wait_seconds=wait) as probe:
                page_port = probe.getsockname()[1]  # released for Vite's --strictPort
    except PortBusy as exc:
        raise _fail(str(exc), 1) from exc
    _run(d, host, listener, api_port, page_port, dev=dev, open_browser=open_browser,
         bundle=UiBundle(None) if dev or ui is False
         else _ui_bundle(ui_dir, allow_build=not no_build),
         ui_required=ui is True or ui_dir is not None)


def _report_running(running: RunningServer, open_browser: bool) -> None:
    if running.stale:
        who = f"pid {running.pid}" if running.pid else "an older haus serve"
        raise _fail(f"already serving this house at {running.url} ({who}), but from old engine "
                    "code. Press Restart engine in the app, or stop that process and run this "
                    "again.", 1)
    _say(f"already serving this house at {running.url}")
    if open_browser:
        webbrowser.open(running.url)


def _run(d: Path, host: str, listener: socket.socket, api_port: int, page_port: int, *,
         dev: bool, open_browser: bool, bundle: UiBundle, ui_required: bool) -> None:
    from typehaus.server.app import create_app
    from typehaus.server.restart_api import ServeLaunch

    if bundle.dist is None and bundle.error and ui_required:
        raise _fail(f"no built editor to serve: {bundle.error}", 2)
    if bundle.error:
        _say(f"the editor did not build:\n{bundle.error}")
    url, api_url = page_url(host, page_port), page_url(host, api_port)
    vite = _start_vite(host, page_port, api_url) if dev else None
    state = None
    restart_requested = threading.Event()
    try:
        def request_restart() -> None:
            restart_requested.set()
            server.should_exit = True

        launch = ServeLaunch(url=url, dev=dev, ui_build_error=bundle.error,
                             request_restart=request_restart)
        application = create_app(d, bundle.dist, warm_payload=True, launch=launch)
        state = application.state.project

        def announce_ready() -> None:
            if vite is not None and not vite.wait_until_reachable(browser_host(host)):
                return
            status = "error" if state.model is None else "ok"
            print(f"HAUS_READY url={url} house={shlex.quote(_shown(d))} model={status}",
                  flush=True)
            if open_browser:
                webbrowser.open(url)

        server = _server(application, host, api_port, announce_ready)
        _say(f"serving {d} on {url}")
        _say("watching the house only: after editing packages/engine/, press Restart engine in "
             "the app or run this again.")
        server.run(sockets=[listener])
    except KeyboardInterrupt:
        pass
    finally:
        if vite is not None:
            vite.stop()
        if state is not None:
            state._flush_writes()  # an edit accepted while shutting down
    if restart_requested.is_set():
        _run_again(api_port, page_port)


def _start_vite(host: str, port: int, engine_url: str) -> Any:
    from typehaus.cli.dev_ui import DevUi, DevUiUnavailable

    checkout = find_checkout_ui()
    if checkout is None:
        raise _fail("--dev needs a source checkout: there is no ui/ here", 2)

    def on_exit(code: int) -> None:
        _say(f"[ui] Vite exited ({code}). The engine is still up at {engine_url}; "
             "stop this command and run it again for the page.")

    try:
        vite = DevUi(checkout, host, port, engine_url, on_exit)
    except DevUiUnavailable as exc:
        raise _fail(str(exc), 2) from exc
    vite.start()
    return vite


def _server(application: Any, host: str, port: int, on_ready: Callable[[], None]) -> Any:
    import uvicorn

    class AnnouncingServer(uvicorn.Server):
        async def startup(self, sockets: list[socket.socket] | None = None) -> None:
            await super().startup(sockets=sockets)
            if self.started:  # listening; a thread, because it may wait on Vite
                threading.Thread(target=on_ready, name="haus-ready", daemon=True).start()

    return AnnouncingServer(uvicorn.Config(
        application, host=host, port=port, timeout_graceful_shutdown=_SHUTDOWN_SECONDS))


def _shown(house: Path) -> str:
    with contextlib.suppress(ValueError):
        return house.relative_to(Path.cwd()).as_posix()
    return str(house)


def _exit_on_signals() -> None:
    """Unwind on SIGTERM and SIGHUP, so Vite is stopped and queued writes land."""
    def leave(signum: int, _frame: Any) -> None:
        raise SystemExit(128 + signum)

    for name in ("SIGTERM", "SIGHUP"):
        number = getattr(signal, name, None)
        # nohup ignores SIGHUP on purpose; leave that alone.
        if number is not None and signal.getsignal(number) is not signal.SIG_IGN:
            signal.signal(number, leave)


def _run_again(api_port: int, page_port: int) -> None:
    """Replace this process with a fresh one on the same ports: new engine code, same pid."""
    os.environ[_RESUME_ENV] = f"{api_port},{page_port}"
    command = [sys.executable, *sys.orig_argv[1:]]
    sys.stdout.flush()
    sys.stderr.flush()
    if os.name == "nt":  # execv there returns the shell to its prompt with the app detached
        raise typer.Exit(subprocess.run(command).returncode)
    os.execv(sys.executable, command)
