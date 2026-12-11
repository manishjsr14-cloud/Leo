# Note on rerun_all_2026-12-12_language_cleanup.md

This run was stopped by its process ids (the rerun_all process and the
M2.6 Radicale check and Radicale server it had started) on the user's
decision on 2026-12-12, so that the named-event fix round could be made and
rerun_all started again from the start. It was **not** stopped at a miss.

The report's heading, "stopped at the first miss", is the script's fixed
heading and is wrong for this run. What it records is true: the Ollama
version matched and m2_7_reminder_check was met
(m2_7_reminder_check_2026-12-12_language_cleanup.md). The M2.6 Radicale
check was running when it was stopped and wrote no report.

Both reports are kept unchanged (AGENTS.md: earlier reports are never rewritten).
