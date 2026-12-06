"""The files a Radicale server for Leo needs: its config and its users file (M2.6).

Used by deploy/radicale/start_radicale.py (the laptop's server) and by
evals/radicale_server.py (the throwaway server of the tests and checks), so
both run with the same settings: deploy/radicale/config.template, bound to
127.0.0.1 only, htpasswd login with a sha512 hash (never the plain
password), each user sees only their own calendars. The data folder must be
outside the repository (the user's rule: the repository is public).
"""

from pathlib import Path

from passlib.hash import sha512_crypt

from leo.paths import PROJECT_ROOT

TEMPLATE = PROJECT_ROOT / "deploy" / "radicale" / "config.template"


# True when `folder` is the repository folder or inside it.
def inside_repo(folder: Path) -> bool:
    return folder.resolve().is_relative_to(PROJECT_ROOT.resolve())


# One htpasswd line: the user and a sha512 hash of the password.
def users_line(user: str, password: str) -> str:
    return f"{user}:{sha512_crypt.hash(password)}\n"


# Write the users file and the filled config into `folder` (made if missing).
# Refuses a folder inside the repository. Returns the config file's path.
def write_server_files(folder: Path, port: int, user: str, password: str,
                       log_level: str = "warning") -> Path:
    if inside_repo(folder):
        raise ValueError(f"Radicale's data folder must be outside the repository: {folder}")
    if not user or not password:
        raise ValueError("RADICALE_USER and RADICALE_PASSWORD must be set in .env")
    folder.mkdir(parents=True, exist_ok=True)
    users, collections = folder / "users", folder / "collections"
    users.write_text(users_line(user, password), encoding="utf-8")
    text = TEMPLATE.read_text(encoding="utf-8").format(
        port=port, users=users.as_posix(), collections=collections.as_posix(),
        log_level=log_level)
    config = folder / "config"
    config.write_text(text, encoding="utf-8")
    return config
