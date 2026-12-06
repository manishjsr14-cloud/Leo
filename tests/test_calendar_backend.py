"""config.yaml calendar.backend picks the CLI's calendar; never a silent mock (M2.6)."""

import pytest

from evals.radicale_server import Server, free_port
from leo.config import Secrets, load_config
from leo.tools.base import Unreachable
from leo.tools.calendar_backend import CalendarNotSetUp, calendar_tools
from leo.tools.registry import call_tool

CONFIG = load_config().calendar
LOGIN = {"radicale_user": "test", "radicale_password": "test"}


# The secrets as given, never read from the developer's .env.
def secrets(**values) -> Secrets:
    return Secrets(_env_file=None, **values)


# "mock" gives the mock calendar and says so.
def test_mock_backend_is_the_mock_and_says_so():
    tools, line = calendar_tools(CONFIG.model_copy(update={"backend": "mock"}), secrets())
    assert "MOCK" in line and call_tool(tools, "get_events", {
        "start": "2026-11-16T00:00:00+05:30", "end": "2026-11-17T00:00:00+05:30"})


# "radicale" without a login in .env refuses to start (no fallback).
def test_radicale_without_a_login_refuses(monkeypatch):
    monkeypatch.delenv("RADICALE_USER", raising=False)
    monkeypatch.delenv("RADICALE_PASSWORD", raising=False)
    with pytest.raises(CalendarNotSetUp):
        calendar_tools(CONFIG.model_copy(update={"backend": "radicale"}), secrets())


# "radicale" with nothing listening: every call says unreachable, never mock events.
def test_radicale_down_is_unreachable_not_the_mock(tmp_path):
    down = Server(folder=tmp_path, port=free_port()).settings(timeout_s=2)
    config = CONFIG.model_copy(update={"backend": "radicale", "radicale": down})
    tools, line = calendar_tools(config, secrets(**LOGIN))
    assert down.url in line
    with pytest.raises(Unreachable):
        call_tool(tools, "get_events", {"start": "2026-11-16T00:00:00+05:30",
                                        "end": "2026-11-17T00:00:00+05:30"})


# The committed config uses Radicale on 127.0.0.1 with its data outside the repository.
def test_committed_config_is_radicale_on_localhost_outside_the_repo():
    from leo.ops.radicale_files import inside_repo

    assert CONFIG.backend == "radicale"
    assert CONFIG.radicale.url.startswith("http://127.0.0.1:")
    assert not inside_repo(CONFIG.radicale.data_dir)
