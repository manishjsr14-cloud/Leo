"""The M2.6 report's cross-check: the CalDAV read vs the .ics files in the data folder."""

from pathlib import Path

import yaml

from evals.m2_6_report import cross_check, disagreements
from evals.radicale_seed import seed_ics, stored, stored_files

SEED = yaml.safe_load(Path("evals/scenarios/m2_6_radicale_set.yaml").read_text("utf-8"))["seed"]


# On the throwaway server both reads hold the same five objects and agree.
def test_files_agree_with_the_caldav_read(fresh_calendar):
    server = fresh_calendar(SEED)
    caldav, files = stored(server), stored_files(server)
    assert set(files) == {e["uid"] for e in SEED}
    assert disagreements(caldav, files) == []
    assert "agrees (5 objects)" in cross_check(caldav, files)[0]


# A missing object or a changed time is flagged; a stopped server lists the files.
def test_disagreements_are_flagged():
    caldav = {e["uid"]: seed_ics(e) for e in SEED}
    moved = {**SEED[0], "start": "2026-12-01T18:00:00+05:30", "end": "2026-12-01T19:00:00+05:30"}
    files = {**{k: v for k, v in caldav.items() if k != "seed-gym"},
             "seed-dentist": seed_ics(moved)}
    found = disagreements(caldav, files)
    assert found[0] == "seed-gym only in the CalDAV read" and found[1].startswith("seed-dentist:")
    assert "DISAGREES" in cross_check(caldav, files)[0]
    assert "server stopped" in cross_check(None, files)[0]
