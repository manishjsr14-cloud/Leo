"""The Radicale setup files (deploy/radicale/, leo/ops/radicale_files.py, M2.6, the user's rule 1).

Localhost only, htpasswd login with a hash, owner-only rights, data outside the
repository, no secrets committed.
"""

from pathlib import Path

import pytest

from leo.config import PROJECT_ROOT
from leo.ops.radicale_files import TEMPLATE, write_server_files


# Fill the template into a temporary folder; returns the config text.
def filled(tmp_path: Path) -> str:
    return write_server_files(tmp_path / "radicale", 5232, "leo", "s3cret").read_text("utf-8")


# The server binds 127.0.0.1 only, logs in by htpasswd (sha512), owner-only rights, no web page.
def test_config_binds_localhost_with_htpasswd(tmp_path):
    text = filled(tmp_path)
    assert "hosts = 127.0.0.1:5232\n" in text and "0.0.0.0" not in text
    for line in ("type = htpasswd", "htpasswd_encryption = sha512", "type = owner_only",
                 "cache_failed_logins_expiry = 0"):
        assert line in text
    assert "[web]\ntype = none" in text.replace("# No web admin page.\n", "")


# The users file holds a sha512 hash, never the password itself.
def test_users_file_holds_only_a_hash(tmp_path):
    filled(tmp_path)
    users = (tmp_path / "radicale" / "users").read_text("utf-8")
    assert users.startswith("leo:$6$") and "s3cret" not in users


# A data folder inside the repository is refused, and so is an empty login.
def test_data_inside_the_repo_or_no_login_is_refused(tmp_path):
    with pytest.raises(ValueError, match="outside the repository"):
        write_server_files(PROJECT_ROOT / "leo_data" / "radicale", 5232, "leo", "pw")
    with pytest.raises(ValueError, match="RADICALE_USER"):
        write_server_files(tmp_path / "r", 5232, "leo", "")
    assert not (PROJECT_ROOT / "leo_data" / "radicale").exists()


# The template has no password or user; .env.example lists the login keys, empty.
def test_no_secrets_committed():
    settings = [line for line in TEMPLATE.read_text("utf-8").splitlines()
                if line.strip() and not line.startswith("#")]
    assert "htpasswd_filename = {users}" in settings
    assert not any("password" in line.lower() or "user =" in line for line in settings)
    example = (PROJECT_ROOT / ".env.example").read_text("utf-8").splitlines()
    assert "RADICALE_USER=" in example and "RADICALE_PASSWORD=" in example


# libpass (passlib, which hashes the password) is pinned.
def test_libpass_is_pinned():
    requirements = (PROJECT_ROOT / "requirements.txt").read_text("utf-8")
    assert "libpass==1.9.4" in requirements
