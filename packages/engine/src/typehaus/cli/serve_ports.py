"""Which port ``haus serve`` takes, and whether this house is already being served."""

from __future__ import annotations

import http.client
import json
import os
import socket
import time
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

API_PORT = 8765
DEV_PAGE_PORT = 5173
PORT_SPAN = 20  # how far past the default to look, for a free port and for a running server

_PROBE_SECONDS = 3.0
_WILDCARDS = frozenset({"0.0.0.0", "::", ""})


class PortBusy(RuntimeError):
    """No port to serve on; the message is for the terminal."""


@dataclass(frozen=True)
class RunningServer:
    url: str
    pid: int | None  # None: it predates the field, so its engine code is old by definition
    stale: bool
    dev: bool


def browser_host(host: str) -> str:
    """The address to open: a wildcard bind is reached on loopback."""
    return "127.0.0.1" if host in _WILDCARDS else host


def page_url(host: str, port: int) -> str:
    name = browser_host(host)
    return f"http://[{name}]:{port}/" if ":" in name else f"http://{name}:{port}/"


def default_ports(first: int) -> range:
    return range(first, first + PORT_SPAN)


def find_running(house: Path, host: str, ports: Iterable[int]) -> list[RunningServer]:
    """Every ``haus serve`` on ``ports`` that is serving ``house``."""
    found = (_probe(house, host, port) for port in ports)
    return [server for server in found if server is not None]


def _probe(house: Path, host: str, port: int) -> RunningServer | None:
    if not _listening(host, port):
        return None
    # http.client, not urllib: an http_proxy setting must not reroute a loopback request.
    connection = http.client.HTTPConnection(browser_host(host), port, timeout=_PROBE_SECONDS)
    try:
        connection.request("GET", "/project")
        project = json.loads(connection.getresponse().read())
        if Path(project["house_dir"]) != house:
            return None
    except (OSError, http.client.HTTPException, ValueError, TypeError, KeyError):
        return None  # something else holds the port
    finally:
        connection.close()
    return RunningServer(
        url=project.get("url") or page_url(host, port), pid=project.get("pid"),
        stale=bool(project.get("engine", {"stale": True})["stale"]),
        dev=bool(project.get("dev")))


def _listening(host: str, port: int) -> bool:
    try:
        with socket.create_connection((browser_host(host), port), timeout=0.5):
            return True
    except OSError:
        return False


def claim(host: str, ports: Iterable[int], *, wait_seconds: float = 0.0) -> socket.socket:
    """Bind the first free port and return the socket, so nothing can take it meanwhile.

    ``wait_seconds`` is for a restart, whose old listener may still be closing."""
    ports = list(ports)
    deadline = time.monotonic() + wait_seconds
    while True:
        for port in ports:
            # Connecting first: BSD lets 127.0.0.1 bind a port another process holds on 0.0.0.0.
            if not _listening(host, port) and (sock := _bind(host, port)) is not None:
                return sock
        if time.monotonic() >= deadline:
            break
        time.sleep(0.1)
    if len(ports) == 1:
        raise PortBusy(f"port {ports[0]} on {host} is already in use")
    raise PortBusy(f"no free port on {host} from {ports[0]} to {ports[-1]}")


def _bind(host: str, port: int) -> socket.socket | None:
    # IPv4 first: "localhost" may list ::1 ahead of the address people type.
    found = sorted(socket.getaddrinfo(host or None, port, type=socket.SOCK_STREAM,
                                      flags=socket.AI_PASSIVE), key=lambda info: info[0])
    family, _type, _proto, _name, address = found[0]
    sock = socket.socket(family, socket.SOCK_STREAM)
    if os.name == "posix":  # on Windows the option would let two servers share the port
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(address)
    except OSError:
        sock.close()
        return None
    return sock
