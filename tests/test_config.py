"""Tests for leo/config.py, using config.yaml and temporary copies of it."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from leo.config import CONFIG_PATH, PROJECT_ROOT, load_config


# The real config.yaml in the repo loads without errors.
def test_real_config_loads():
    config = load_config()
    assert config.server.port == 8000


# The primary model is the GPU-only build, with thinking turned off.
def test_primary_model_is_leo_qwen3_without_thinking():
    primary = load_config().llm.primary
    assert primary.model == "leo-qwen3"
    assert primary.think is False


# A config missing the primary model name is rejected.
def test_missing_primary_model_is_rejected(tmp_path: Path):
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    del data["llm"]["primary"]["model"]
    broken = tmp_path / "config.yaml"
    broken.write_text(yaml.safe_dump(data), encoding="utf-8")

    with pytest.raises(ValidationError):
        load_config(broken)


# The database path is leo_data/leo.db under the project folder.
def test_db_path_resolves_under_project():
    storage = load_config().storage
    assert storage.resolved_db_path() == PROJECT_ROOT / "leo_data" / "leo.db"


# The agent step limit comes from config.yaml (6 since M1.7) and must be at least 1.
def test_agent_max_steps_is_loaded_and_checked(tmp_path: Path):
    assert load_config().agent.max_steps == 6
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    data["agent"]["max_steps"] = 0
    broken = tmp_path / "config.yaml"
    broken.write_text(yaml.safe_dump(data), encoding="utf-8")

    with pytest.raises(ValidationError):
        load_config(broken)


# The supervisor hop limit comes from config.yaml and must be at least 1.
def test_max_hops_is_loaded_and_checked(tmp_path: Path):
    assert load_config().graph.max_hops == 8
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    data["graph"]["max_hops"] = 0
    broken = tmp_path / "config.yaml"
    broken.write_text(yaml.safe_dump(data), encoding="utf-8")

    with pytest.raises(ValidationError):
        load_config(broken)


# The language section gives the parser's time zone (IST).
def test_language_section_loads():
    assert load_config().language.timezone == "Asia/Kolkata"


# The research section loads, and an unknown key in it is rejected.
def test_research_section_loads_and_rejects_unknown_keys(tmp_path: Path):
    research = load_config().research
    assert research.timezone == "Asia/Kolkata"
    assert research.max_redirects == 5
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    data["research"]["api_key"] = "x"
    broken = tmp_path / "config.yaml"
    broken.write_text(yaml.safe_dump(data), encoding="utf-8")

    with pytest.raises(ValidationError):
        load_config(broken)


# The machines section names the laptop and desktop GPUs for report headers.
def test_machines_section_loads():
    assert load_config().machines == {"laptop": "GTX 1650", "desktop": "RTX 3060"}


# Calendar settings load, and a part-of-day window must lie inside the day.
def test_calendar_windows_are_loaded_and_checked(tmp_path: Path):
    calendar = load_config().calendar
    assert calendar.default_event_minutes == 60
    assert calendar.day_parts["afternoon"] == (12, 16)
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    data["calendar"]["day_parts"]["night"] = [20, 25]
    broken = tmp_path / "config.yaml"
    broken.write_text(yaml.safe_dump(data), encoding="utf-8")

    with pytest.raises(ValidationError):
        load_config(broken)


def test_waking_hours_and_hinglish_ratio_load_and_are_checked(tmp_path: Path):
    config = load_config()
    assert config.calendar.waking_hours == (6, 23)
    assert config.language.hinglish_min_ratio == 0.2
    text = Path("config.yaml").read_text(encoding="utf-8").replace(
        "waking_hours: [6, 23]", "waking_hours: [23, 6]")
    bad = tmp_path / "config.yaml"
    bad.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(bad)


# How long a pending action waits for its answer (follow-up to M2.5).
def test_approval_expiry_minutes():
    assert load_config().approval.expiry_minutes == 10
