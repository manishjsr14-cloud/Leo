"""The M2.6 check's restart: Leo's later turns in a new process (R08).

Run by evals/m2_6_radicale_check.py with a JSON job file; it loads the
config, the embedder and the model again, opens new database connections
and a new CalDAV connection to the same throwaway server, continues the same
conversation (thread) and writes the turn records to the job's output file.

  python -m evals.m2_6_child <job.json>
"""

import json
import sys
from datetime import datetime
from pathlib import Path

from evals import check_tracing
from evals.m2_3b_check_turns import MemoryTimedChat
from evals.m2_6_turns import radicale_graph, run_text
from evals.radicale_server import Server
from leo.llm import gateway
from leo.llm.warmup import load_model
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder


# Run the job's messages and write their records.
def main() -> None:
    job = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    config, db = gateway.load_config(), Path(job["db"])
    check_tracing.start("m2_6_radicale_check", db.stem)  # its own process: tag it too
    server = Server(folder=Path(job["folder"]), port=job["port"])  # already running
    load_model(config)
    bank = open_bank(open_db(db), load_embedder(config.embedder), config.memory,
                     config.embedder.dimension)
    chat, log, runs = MemoryTimedChat(), [], []
    graph = radicale_graph(config, db, server, bank, datetime.fromisoformat(job["now"]),
                           chat, log, runs)
    records = [run_text(graph, chat, log, runs, server, job["thread"], text)
               for text in job["texts"]]
    Path(job["out"]).write_text(json.dumps(records, default=str, ensure_ascii=False),
                                encoding="utf-8")


if __name__ == "__main__":
    main()
