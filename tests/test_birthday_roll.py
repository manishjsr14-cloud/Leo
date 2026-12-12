"""The yearly roll (M2.9, rule 3): after a birthday reminder fires, next year's
pair exists exactly once, also when both reminders fire in the same step."""

from datetime import date, datetime

from leo.config import load_config
from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.birthday_roll import set_pair
from leo.reminders.scheduler import fire_due, roll

CFG = load_config().birthdays


# A database with contact Rohan (2 Dec) and his 2026 pair.
def rohan(tmp_path):
    db = guarded(open_db(tmp_path / "leo.db"))
    with db.write() as c:
        c.execute("INSERT INTO contacts (id, name, day, month, event_uid, created_at) VALUES "
                  "(1, 'Rohan', 2, 12, 'u', '2026-11-30T09:00:00+05:30')")
        set_pair(c, {"id": 1, "name": "Rohan"}, date(2026, 12, 2),
                 datetime.fromisoformat("2026-11-30T09:00:00+05:30"), CFG.eve_time,
                 CFG.day_time)
    return db


# The unfired reminders' due times.
def unfired(db) -> list[str]:
    with db.read() as c:
        return [r[0] for r in c.execute("SELECT due_at FROM reminders WHERE claimed_at IS NULL "
                                        "ORDER BY due_at")]


# Both fire in one step at 2 Dec 08:00; next year's pair is set once.
def test_roll_once(tmp_path):
    db, shown = rohan(tmp_path), []
    at = datetime.fromisoformat("2026-12-02T08:00:00+05:30")
    for fired in fire_due(db, shown.append, at, 60):
        roll(db, fired, at, CFG)
    assert [f["due"] for f in shown] == ["2026-12-01T20:00:00+05:30",
                                         "2026-12-02T08:00:00+05:30"]
    assert unfired(db) == ["2027-12-01T20:00:00+05:30", "2027-12-02T08:00:00+05:30"]
    assert roll(db, {"id": 2}, at, CFG) == []  # rolled already: nothing new
    assert len(unfired(db)) == 2


# A reminder that is no birthday's rolls nothing.
def test_other_reminder(tmp_path):
    db = rohan(tmp_path)
    with db.write() as c:
        rid = c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES ('x', "
                        "'2026-12-01T10:00:00+05:30', '2026-11-30T09:00:00+05:30')").lastrowid
    assert roll(db, {"id": rid}, datetime.fromisoformat("2026-12-01T10:00:00+05:30"), CFG) == []
