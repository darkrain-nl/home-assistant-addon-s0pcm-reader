"""Version detection and Supervisor API helper utilities."""

import asyncio
import functools
import http.client
import logging
import os
from pathlib import Path
import re
import socket
from typing import cast
import urllib.error
import urllib.request

from pydantic import BaseModel, SecretStr, ValidationError
import yaml

logger = logging.getLogger(__name__)


class SupervisorResponse[T](BaseModel):
    """Describe a Supervisor API response envelope."""

    data: T


class CoreInfo(BaseModel):
    """Describe the Supervisor core info payload."""

    version: str | None = None


class LocalConfig(BaseModel):
    """Describe the version field of a local config.yaml."""

    version: str


class MqttService(BaseModel):
    """Describe the Supervisor MQTT service payload."""

    host: str | None = None
    port: int | None = None
    username: SecretStr | None = None
    password: SecretStr | None = None


class UnixHTTPConnection(http.client.HTTPConnection):
    """Define an HTTP connection over a Unix socket."""

    def __init__(self, host: str, *, socket_path: str, timeout: float) -> None:
        """Initialize the connection."""
        super().__init__(host, timeout=timeout)
        self._socket_path = socket_path

    def connect(self) -> None:
        """Connect to the Unix socket."""
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self._socket_path)


class UnixSocketHandler(urllib.request.HTTPHandler):
    """Define a urllib handler for HTTP over a Unix socket."""

    def __init__(self, socket_path: str) -> None:
        """Initialize the handler."""
        super().__init__()
        self._socket_path = socket_path

    def http_open(self, req: urllib.request.Request) -> http.client.HTTPResponse:
        """Open the request over the Unix socket."""
        return self.do_open(functools.partial(UnixHTTPConnection, socket_path=self._socket_path), req)


def has_supervisor() -> bool:
    """Return whether the app runs under the Supervisor."""
    return bool(os.getenv("SUPERVISOR_SOCKET") or os.getenv("SUPERVISOR_TOKEN"))


def open_supervisor(path: str) -> http.client.HTTPResponse:
    """Open a Supervisor API path, using TCP only without a socket."""
    if socket_path := os.getenv("SUPERVISOR_SOCKET"):
        logger.debug(f"Supervisor API: {path} via Unix socket")
        return cast(
            http.client.HTTPResponse,
            urllib.request.build_opener(UnixSocketHandler(socket_path)).open(f"http://localhost{path}", timeout=5),
        )
    logger.debug(f"Supervisor API: {path} via TCP")
    return cast(
        http.client.HTTPResponse,
        urllib.request.urlopen(
            urllib.request.Request(
                f"http://supervisor{path}", headers={"Authorization": f"Bearer {os.environ['SUPERVISOR_TOKEN']}"}
            ),
            timeout=5,
        ),
    )


async def get_version() -> str:
    """Detect application version from environment or config.yaml."""
    # Check environment variable set in container.
    version = os.getenv("S0PCM_READER_VERSION")
    if version:
        return version

    # Fallback to local config.yaml during development.
    script_path = Path(__file__).resolve()
    script_dir = script_path.parent
    search_paths = [
        script_dir / "../../../config.yaml",
        script_dir / "../../config.yaml",
        script_dir / "config.yaml",
        Path("./config.yaml"),
    ]

    def _read_version() -> str | None:
        for path in search_paths:
            if path.exists():
                try:
                    with path.open() as f:
                        return f"{LocalConfig.model_validate(yaml.safe_load(f)).version} (local)"
                except OSError, yaml.YAMLError, ValidationError:
                    pass
        return None

    res = await asyncio.to_thread(_read_version)
    if res:
        return res

    return "dev"


async def get_mqtt_service() -> MqttService | None:
    """Fetch MQTT service credentials from the Supervisor API."""
    if not has_supervisor():
        return None

    try:

        def _fetch() -> MqttService | None:
            with open_supervisor("/services/mqtt") as response:
                if response.status == 200:
                    return SupervisorResponse[MqttService].model_validate_json(response.read()).data
                logger.warning(f"Supervisor MQTT discovery returned HTTP {response.status}")
            return None

        return await asyncio.to_thread(_fetch)
    except (urllib.error.URLError, ValueError, OSError) as e:
        logger.warning(f"Supervisor MQTT discovery failed: {e}")
    return None


def parse_localized_number(value_str: str) -> float | None:
    """Parse localized number strings containing dots or commas."""
    if not value_str:
        return None

    # Strip unit suffixes and retain numerical chars.
    clean_state = value_str
    for unit in ["m³", "m3", "kwh", "l/min", "l"]:
        if unit in clean_state:
            clean_state = clean_state.replace(unit, "")

    clean_state = "".join(c for c in clean_state if c.isdigit() or c in ".,-")

    # Normalize decimal and thousands separators.
    dot_count = clean_state.count(".")
    comma_count = clean_state.count(",")

    if dot_count > 1 or comma_count > 1 or (dot_count == 1 and comma_count == 1):
        if comma_count > dot_count:
            clean_state = clean_state.replace(",", "")
        elif dot_count > comma_count:
            clean_state = clean_state.replace(".", "").replace(",", ".")
        elif dot_count == 1 and comma_count == 1:
            if clean_state.find(".") < clean_state.find(","):
                clean_state = clean_state.replace(".", "").replace(",", ".")
            else:
                clean_state = clean_state.replace(",", "")
        else:
            # Multiple conflicting separators.
            clean_state = clean_state.replace(".", "").replace(",", "")

    elif comma_count == 1 and "." not in clean_state:
        # Single comma treated as decimal.
        clean_state = clean_state.replace(",", ".")

    try:
        if not clean_state.strip():
            return None
        return float(clean_state)
    except ValueError, TypeError:
        return None


async def get_ha_core_version() -> str | None:
    """Fetch Home Assistant Core version from Supervisor API."""
    if not has_supervisor():
        return None

    try:

        def _fetch() -> str | None:
            with open_supervisor("/core/info") as response:
                if response.status == 200:
                    return SupervisorResponse[CoreInfo].model_validate_json(response.read()).data.version
            return None

        return await asyncio.to_thread(_fetch)
    except (urllib.error.URLError, ValueError, OSError) as e:
        logger.debug(f"Supervisor API /core/info failed: {e}")
    return None


def parse_ha_version(version_str: str | None) -> tuple[int, ...]:
    """Parse version string into integer tuple for comparison."""
    if not version_str:
        return (0, 0, 0)

    parts = version_str.split(".")
    parsed_parts = []
    for p in parts:
        match = re.match(r"^(\d+)", p)
        if match:
            parsed_parts.append(int(match.group(1)))
        else:
            parsed_parts.append(0)
    return tuple(parsed_parts)
