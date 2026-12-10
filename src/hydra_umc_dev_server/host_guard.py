# =============================================================================
# HYDRA-UMC-DEV-SERVER - src/hydra_umc_dev_server/host_guard.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Refuse a request that reached an open service on loopback under somebody else's name.

A service that listens on loopback with no token trusts that only this machine calls it. A browser on this machine breaks that: any web page
can point its own domain at 127.0.0.1 (DNS rebinding) and then read and post to the service as if it were part of that site. The browser
still says which name it asked for, in the `Host` header, and where the page came from, in `Origin`. So, while no credential is configured
and the service listens on loopback, a request is served only when those headers name this machine (`localhost`, a loopback address, or a
name listed in the environment variable `<PACKAGE>_ALLOWED_HOSTS`, comma separated); anything else gets `421`. A service with a token, or
one that listens on another address (which needs a token), is not affected.
"""
from __future__ import annotations

import ipaddress
import json
import os
from collections.abc import Mapping
from http.server import BaseHTTPRequestHandler
from typing import Any
from urllib.parse import urlsplit

_PACKAGE = (__package__ or __name__).split(".", 1)[0]
ENV_ALLOWED_HOSTS = f"{_PACKAGE.upper()}_ALLOWED_HOSTS"
_CREDENTIALS = ("token", "tokens", "identity_key", "enroll_token")


def host_name(authority: str) -> str:
    """The name in a `Host` header or in the authority of an origin: without the port and the brackets, in lower case ("" when unreadable)."""
    try:
        return (urlsplit(f"//{authority.strip()}").hostname or "").rstrip(".")
    except ValueError:
        return ""


def _is_loopback(name: str) -> bool:
    if name == "localhost":
        return True
    try:
        return ipaddress.ip_address(name).is_loopback
    except ValueError:
        return False


def foreign_header(headers: Any, environ: Mapping[str, str] | None = None) -> str | None:
    """The header ("Host" or "Origin") that names something other than this machine, or None when both are fine. A request without them
    is not a browser's and passes."""
    env = os.environ if environ is None else environ
    allowed = {host_name(item) for item in env.get(ENV_ALLOWED_HOSTS, "").split(",") if item.strip()}

    def ours(name: str) -> bool:
        return bool(name) and (_is_loopback(name) or name in allowed)

    host = headers.get("Host")
    if host is not None and not ours(host_name(host)):
        return "Host"
    origin = headers.get("Origin")
    if origin is not None:
        try:
            name = (urlsplit(origin.strip()).hostname or "").rstrip(".")
        except ValueError:
            name = ""
        if not ours(name):
            return "Origin"
    return None


class HostGuardMixin(BaseHTTPRequestHandler):
    """Put first among the bases of a request handler: every method is checked before it is dispatched."""

    def has_credential(self) -> bool:
        """Whether the service asks callers for something a web page does not have. Override where it is kept elsewhere."""
        for name in _CREDENTIALS:
            value = getattr(self.server, name, None)
            if isinstance(value, Mapping):
                value = any(value.values())
            if value:
                return True
        return False

    def parse_request(self) -> bool:
        if not super().parse_request():
            return False
        address = getattr(self.server, "server_address", ("",))[0]
        if self.has_credential() or not _is_loopback(str(address)):
            return True
        header = foreign_header(self.headers)
        if header is None:
            return True
        body = json.dumps({"error": f"the {header} header does not name this machine (see {ENV_ALLOWED_HOSTS})"}).encode("utf-8")
        self.close_connection = True
        self.send_response(421)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)
        return False
