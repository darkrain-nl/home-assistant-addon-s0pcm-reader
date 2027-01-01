"""Unit tests for Supervisor API access over its Unix socket."""

from http.server import BaseHTTPRequestHandler
import json
import logging
import os
from socketserver import UnixStreamServer
import threading
from unittest.mock import AsyncMock, MagicMock

import pytest

from recovery import StateRecoverer
import state as state_module
import utils

RESPONSES = {
    "/services/mqtt": {"data": {"host": "core-mosquitto", "port": 1883, "username": "user", "password": "pass"}},
    "/core/info": {"data": {"version": "2027.1.0"}},
    "/core/api/states": [{"entity_id": "sensor.s0pcmreader_1_total", "state": "1234"}],
    "/core/api/states/sensor.s0pcmreader_1_total": {"entity_id": "sensor.s0pcmreader_1_total", "state": "1234"},
}


@pytest.fixture
def supervisor_requests(mocker, tmp_path):
    """Serve the Supervisor API on a socket and record requests."""
    requests = []

    class Handler(BaseHTTPRequestHandler):
        """Define a Supervisor API request handler."""

        def do_GET(self):
            """Answer known paths and reject the rest."""
            requests.append((self.path, self.headers["Host"], self.headers["Authorization"]))
            self.send_response(200 if self.path in RESPONSES else 403)
            self.end_headers()
            self.wfile.write(json.dumps(RESPONSES.get(self.path)).encode())

        def log_message(self, format, *args):
            """Silence request logging."""

        def address_string(self):
            """Return a fixed name, as Unix peers have no address."""
            return "app"

    mocker.patch.dict(os.environ, {"SUPERVISOR_SOCKET": str(tmp_path / "s.sock")}, clear=True)
    with UnixStreamServer(str(tmp_path / "s.sock"), Handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        yield requests
        server.shutdown()


@pytest.mark.parametrize("environ", [{}, {"SUPERVISOR_TOKEN": "test_token"}])
async def test_socket_never_sends_token(supervisor_requests, mocker, caplog, environ):
    """Verify every call uses the socket, with or without a token."""
    caplog.set_level(logging.DEBUG)
    mocker.patch.dict(os.environ, environ)
    mock_tcp = mocker.patch("urllib.request.urlopen")
    recoverer = StateRecoverer(state_module.get_context(), AsyncMock())

    service = await utils.get_mqtt_service()
    assert service is not None
    assert service.host == "core-mosquitto"
    assert service.password is not None
    assert service.password.get_secret_value() == "pass"
    assert await utils.get_ha_core_version() == "2027.1.0"
    assert [state.state for state in await recoverer.fetch_all_ha_states()] == ["1234"]
    assert await recoverer.fetch_ha_state("sensor.s0pcmreader_1_total") == "1234"

    assert supervisor_requests == [
        ("/services/mqtt", "localhost", None),
        ("/core/info", "localhost", None),
        ("/core/api/states", "localhost", None),
        ("/core/api/states/sensor.s0pcmreader_1_total", "localhost", None),
    ]
    mock_tcp.assert_not_called()
    assert caplog.text.count("via Unix socket") == 4
    assert "via TCP" not in caplog.text


async def test_socket_http_error(supervisor_requests, mocker):
    """Verify a rejected socket request is logged as a warning."""
    mocker.patch.dict(RESPONSES, clear=True)
    mock_warning = mocker.patch("utils.logger.warning")

    assert await utils.get_mqtt_service() is None
    assert "HTTP Error 403" in mock_warning.call_args[0][0]


async def test_unreachable_socket_does_not_use_tcp(mocker, tmp_path):
    """Verify a broken socket is reported instead of hidden by TCP."""
    mocker.patch.dict(
        os.environ, {"SUPERVISOR_SOCKET": str(tmp_path / "missing.sock"), "SUPERVISOR_TOKEN": "test_token"}
    )
    mock_tcp = mocker.patch("urllib.request.urlopen")
    mock_warning = mocker.patch("utils.logger.warning")

    assert await utils.get_mqtt_service() is None
    assert "Supervisor MQTT discovery failed" in mock_warning.call_args[0][0]
    mock_tcp.assert_not_called()


async def test_tcp_fallback_sends_token(mocker, caplog):
    """Verify TCP with the token is used when no socket is offered."""
    caplog.set_level(logging.DEBUG)
    mocker.patch.dict(os.environ, {"SUPERVISOR_TOKEN": "test_token"}, clear=True)
    mock_tcp = mocker.patch("urllib.request.urlopen", return_value=MagicMock())

    utils.open_supervisor("/core/info")

    request = mock_tcp.call_args[0][0]
    assert request.full_url == "http://supervisor/core/info"
    assert request.get_header("Authorization") == "Bearer test_token"
    assert "Supervisor API: /core/info via TCP" in caplog.text
    assert "test_token" not in caplog.text
