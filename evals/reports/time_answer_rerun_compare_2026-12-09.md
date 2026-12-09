# M2.7 follow-up (answering "when?"): rerun comparison (2026-12-09)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.21 (from the reports' headers).
Commit of the reruns: df7a44f. Progress file: `rerun_all_2026-12-09_time_answer.md`. Compared with the M2.7 reruns of the same day (suffix `m2_7`).

## Result

Every check on the list was met; none stopped the run:

- M2.7 reminder check: met, no MISSED line.
- M2.6 Radicale: standing misses only (R01 turn 1, R11 turn 1; 13 of 15), as before.
- M2.5 approval set and B01-B06 (ending set): met.
- M2.3c kind, noun, lookup, event-question, first and fix-round sets: met.
- M2.3b memory: standing miss only (fix round Recall@5 8/12).
- M2.3b plans: met (plans stored 0 of 8, facts stored 6 of 6), the same parts as the `m2_7` run.
- M2.4 restart: met.
- M1.10 (scorer v2): only t09 newly failing (excluded).

## P12 in the plans check (the user asked for this)

- `m2_7` run: P12 "I'm meeting Rohan this evening." got a model-written reply ("I see you're meeting Rohan this evening. Would you like me to add that to your calendar?"), 1 LLM call.
- This run: P12 got the code-written offer "'Meeting', Fri 27 Nov, evening: should I add this to your calendar? If yes, at what time?", no LLM call (the part-of-day rule: "this evening" alone is today at the set's 09:00).
- Nothing was stored for P12 in either run (kept out by the plan rule), no tool call ran, and the plans part is unchanged (0 of 8).
- The next message (P13) did not drop the offer: the plans check runs every message as its own conversation (`evals/m2_3b_check_turns.py` calls `run_turn` with no thread id and no history), so no pending question carries over and P13's reply has no "not added" line. P13's reply differs only in the model's wording; its storage result is the same.
- Across the whole plans check, P12 is the only message whose reply changed between a model-written and a code-written one; no message's stored, replaced, kept-out, agents or tool calls changed.
