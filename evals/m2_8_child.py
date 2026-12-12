"""The M2.8 check's restart: Leo's scheduler start in a new process (N06).

Run by evals/m2_8_turns.py with a JSON job file. The new process opens new
connections to the same temporary database and starts as the CLI does: the
catch-up (missed reminders), then the phone push sync, both at the job's "at",
with the real ntfy client pointed at the parent's fake ntfy server (whose
clock is the parent's). The turn has no message, so no model is loaded. What
fired and what the sync did are written to the job's output file.

  python -m evals.m2_8_child <job.json>
"""

import json
import sys
from datetime import datetime
from pathlib import Path

from leo.config import load_config
from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.catchup import catch_up
from leo.reminders.notify import mock_notifier
from leo.reminders.push import ntfy_client
from leo.reminders.push_sync import push_syncer
from leo.reminders.scheduler import fire_due, lost_reminders


# Start at the job's time and write what fired and what the push sync did.
def main() -> None:
    job = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    at, fired = datetime.fromisoformat(job["at"]), []
    catch_up(guarded(open_db(Path(job["db"]))), mock_notifier(fired), at, job["late_after"],
             fire_due, lost_reminders)
    cfg = load_config().push.model_copy(update={"privacy": job["privacy"]})
    ntfy = ntfy_client(job["url"], job["topic"], "", cfg.timeout_seconds)
    done = push_syncer(guarded(open_db(Path(job["db"]))), ntfy, cfg)(at)
    Path(job["out"]).write_text(json.dumps({"fired": fired, "sync": done}), encoding="utf-8")


if __name__ == "__main__":
    main()
