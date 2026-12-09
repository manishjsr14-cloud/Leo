"""The M2.7 check's restart: Leo's scheduler in a new process (M08).

Run by evals/m2_7_turns.py with a JSON job file. The new process opens new
connections to the same temporary database and starts the scheduler as the
CLI does at start: the catch-up at the job's "start" time (the moment Leo is
restarted), then the scheduler's fire step at the job's "at". The turn has no
message, so the model and the graph are not loaded. The firings (mock
notifier) are written to the job's output file.

  python -m evals.m2_7_child <job.json>
"""

import json
import sys
from datetime import datetime
from pathlib import Path

from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.catchup import catch_up
from leo.reminders.notify import mock_notifier
from leo.reminders.scheduler import fire_due, lost_reminders


# Start, fire at the job's time, and write what fired.
def main() -> None:
    job = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    db, fired = guarded(open_db(Path(job["db"]))), []
    notify = mock_notifier(fired)
    catch_up(db, notify, datetime.fromisoformat(job["start"]), job["late_after"], fire_due,
             lost_reminders)
    fire_due(db, notify, datetime.fromisoformat(job["at"]), job["late_after"])
    Path(job["out"]).write_text(json.dumps(fired), encoding="utf-8")


if __name__ == "__main__":
    main()
