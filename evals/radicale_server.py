"""A throwaway Radicale server for the tests and the M2.6 check (never the real calendar).

start_server(folder) writes the same config as the laptop's server
(leo/ops/radicale_files.py) into a temporary folder, picks a free port on
127.0.0.1, starts `python -m radicale` and waits until it answers. stop()
ends it; start() starts it again on the same folder and port (the check's
R09 stops it on purpose). The login is a fixed test user and password,
used only for this server.
"""

import socket
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import httpx

from leo.config import RadicaleConfig
from leo.ops.radicale_files import write_server_files

TEST_USER, TEST_PASSWORD = "leo-test", "throwaway-test-password"


# A port on 127.0.0.1 that nothing listens on right now.
def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


# True when something listens on 127.0.0.1:port.
def answers(port: int) -> bool:
    with socket.socket() as sock:
        sock.settimeout(0.2)
        return sock.connect_ex(("127.0.0.1", port)) == 0


# True when Radicale answers an HTTP request (any status), not just the TCP port.
def serves(url: str) -> bool:
    try:
        httpx.get(url, timeout=2)
        return True
    except httpx.HTTPError:
        return False


@dataclass
class Server:
    """One throwaway Radicale: its folder, port and process."""

    folder: Path
    port: int
    process: subprocess.Popen | None = None

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}/"

    # Leo's settings for this server (calendar "leo", short timeout).
    def settings(self, timeout_s: float = 3) -> RadicaleConfig:
        return RadicaleConfig(url=self.url, calendar="leo", data_dir=self.folder,
                              timeout_s=timeout_s)

    # Start Radicale and wait (up to 20 s) until it answers HTTP requests.
    def start(self) -> "Server":
        config = write_server_files(self.folder, self.port, TEST_USER, TEST_PASSWORD)
        log = (self.folder / "radicale.log").open("ab")
        self.process = subprocess.Popen([sys.executable, "-m", "radicale", "--config",
                                         str(config)], stdout=log, stderr=log)
        deadline = time.monotonic() + 20
        while not (answers(self.port) and serves(self.url)):
            if self.process.poll() is not None or time.monotonic() > deadline:
                raise RuntimeError(f"Radicale did not start; see {self.folder / 'radicale.log'}")
            time.sleep(0.1)
        return self

    # Stop Radicale and wait until the port is closed.
    def stop(self) -> None:
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            self.process.wait(timeout=10)
        self.process = None
        deadline = time.monotonic() + 10  # Windows keeps the port open a moment longer
        while answers(self.port) and time.monotonic() < deadline:
            time.sleep(0.1)


# A new throwaway server on `folder` and a free port, started.
def start_server(folder: Path) -> Server:
    return Server(folder=folder, port=free_port()).start()
