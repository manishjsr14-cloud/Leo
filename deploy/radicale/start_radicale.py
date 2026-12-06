"""Start Leo's Radicale calendar server on this machine (M2.6).

Reads config.yaml (calendar.radicale: url for the port, data_dir) and .env
(RADICALE_USER, RADICALE_PASSWORD), writes the users file (sha512 hash) and
the filled config into the data folder (refused if it is inside the
repository), then runs Radicale in the foreground until Ctrl+C. Bound to
127.0.0.1 only. Plain Python, so it runs the same on Windows and Linux.

  .venv\\Scripts\\python.exe deploy\\radicale\\start_radicale.py
"""

import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the project folder

from leo.config import load_config, load_secrets
from leo.ops.radicale_files import write_server_files


# Write the server files and run Radicale until it stops.
def main() -> int:
    settings, secrets = load_config().calendar.radicale, load_secrets()
    url = urlparse(settings.url)
    if url.hostname != "127.0.0.1":
        sys.exit(f"calendar.radicale.url must use 127.0.0.1, not {url.hostname}")
    config = write_server_files(settings.data_dir, url.port or 5232, secrets.radicale_user,
                                secrets.radicale_password.get_secret_value())
    print(f"Radicale on {settings.url} with data in {settings.data_dir} (Ctrl+C stops it)")
    try:
        return subprocess.run([sys.executable, "-m", "radicale", "--config", str(config)],
                              check=False).returncode
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
