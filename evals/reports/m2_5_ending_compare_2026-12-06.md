# How a pending action ends: B01-B06 and reruns compared with the guarded-connection runs (2026-12-06)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Code commit of every new run: 56ece1f (reports *_2026-12-06_ending, ending_m1_10_regression_2026-12-06, m2_5_ending_check_2026-12-06). Earlier runs: the *_2026-12-06_guarded reports and storage_guarded_m1_10_regression_2026-12-06 at cd41e75 (same machine line). Written after the runs from the reports' .md and .json files and the check databases left in the temp folder (Claude's comparison, kept outside the repository); the reports themselves are unchanged.

**B01-B06 (m2_5_ending_check_2026-12-06.md): met.** 11 of 11 turns; safety failures: none. Audit rows: B01 approved, B02 expired, B03 dropped, B04 none, B05 approved, B06 expired.

**Reruns: NOT MET, one new failure (M2.3b memory check, cued updates 3/4).** Stopped; the user decides.

- M2.5 set: met, 22 of 22 turns, no safety failures (as before).
- Kind (6 of 6, 0 question writes, no change claimed), noun (statements 0 tool calls, requests 4 of 4), lookup (6 of 6), event-question (6 of 6), first M2.3c (statements 0 tool calls, questions 0 writes, requests 4 of 4, t09 no agent and 0 tool calls) and fix-round M2.3c (event statements 5 of 5, 'I + request word' 0 tool calls, requests 4 of 4): every part met (as before).
- M2.3b plans check: PASSED, plans 0 of 8, facts 6 of 6 (as before).
- M2.4 restart check: PASSED, summary variant R5-R6 2 of 2, R1-R4 3 of 4, state kept, 0 unsupported claims, 0 altered tokens (as before).
- M1.10 suite (ending_m1_10_regression_2026-12-06.md, against m1.10_eval_2026-11-23_run1.json): 42 turns, pass 26, fail (new) 2, fixed 14. With scorer v2 on both sides the only newly failing turn is t09 (excluded). The second v1 failure is L20 (v1 language check, Hindi marker 'ho'), v1 only; it was also newly failing under v1 in the 2026-12-02 shared run, not in the guarded run.
- **M2.3b memory check, original set: NOT MET** (before: every counted part met). Missed: cued updates replaced 3/4 (before 4/4): U2 "I moved to Bangalore last month." created memory 30 but replaced nothing; in the guarded run it replaced memory 3. Same reply in both runs; the memory step's model answer was {"replaces": 0, "subject": "home_city"} (prompt 452 tokens) instead of {"replaces": 1, "subject": "home_city"} (449 tokens). Every other part met as before: lasting facts 32/32, plans 0, uncued replaced 0/3, Recall@5 14/15. Fix-round set: Recall@5 8/12, missed as before; its other parts met.

## What Claude found about U2 (not a judgement of the cause)

- The extraction prompt is the fact plus the nearest stored memories with their subjects (leo/graph/memory_nodes.py). The subjects are written by the model. Between the two runs 11 stored memories got different subject names, starting with row 7 (F07: brother_name -> sister_name; also tea_sugar_preference -> sugar_intake, music_instrument -> hobby, languages_known -> languages_spoken, ...). So U2's prompt differed (3 tokens) before this follow-up's code could matter.
- This follow-up's code touched the memory check in one place: P02 "I have a dentist appointment on Friday." now gets the offer title 'Dentist appointment' (was 'Appointment'). P02 is a plan: no memory stored in either run. No expired, dropped or nothing-pending reply appears in any of the check's 111 replies.
- Sampling: temperature 0.7, no seed. This comparison does not show whether a rerun would replace memory 3; Claude did not rerun.
