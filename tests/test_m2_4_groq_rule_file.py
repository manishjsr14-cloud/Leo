"""Shape checks for the frozen Groq fallback rule file (no network here)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
RULE = ROOT / "evals/scenarios/m2_4_groq_rule.yaml"
SCHEMAS = ["supervisor", "calendar_first_step", "calendar_step", "research_first_step",
           "research_step", "productivity_first_step", "productivity_step",
           "memory_extraction", "summary"]


# Load the rule file.
def load() -> dict:
    with RULE.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


# One smoke call per schema plus the summary, ids S1-S9 in order.
def test_smoke_has_one_call_per_schema():
    calls = load()["smoke"]["calls"]
    assert [c["id"] for c in calls] == [f"S{n}" for n in range(1, 10)]
    assert [c["schema"] for c in calls] == SCHEMAS


# The suite rule names its files and the 10 % rate-limit line.
def test_suite_rule_fields():
    suite = load()["suite"]
    assert suite["file"] == "evals/scenarios/m1_10_suite.yaml"
    assert suite["rate_limits"]["inconclusive_above"] == 0.10
    for path in suite["reference_only"]:
        assert (ROOT / path).exists()


SET2 = ROOT / "evals/scenarios/m2_4_groq_smoke2_set.yaml"


# The corrected smoke set: same ids and schemas, calendar steps from an agent
# run, and S1, S4-S9 unchanged from the first set.
def test_corrected_smoke_set():
    with SET2.open(encoding="utf-8") as f:
        new = yaml.safe_load(f)
    old = {c["id"]: c for c in load()["smoke"]["calls"]}
    calls = new["calls"]
    assert [c["schema"] for c in calls] == SCHEMAS
    for call in calls:
        if call["id"] in ("S2", "S3"):
            assert call["source"] == "calendar_agent_run"
        else:
            assert call == old[call["id"]]
    assert new["calendar_run"]["events"][0]["id"] == "smoke-evt-doctor"
