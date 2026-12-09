# M2.6 reruns on the mock backend compared with the ending runs (2026-12-09)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 99-100 %); Ollama: 0.40.21
Code commit of every new run: 3dca8aa (reports *_2026-12-09_m2_6, m2_6_m1_10_regression_2026-12-09). Earlier runs: the *_2026-12-06_ending reports, m2_5_ending_check_2026-12-06 and ending_m1_10_regression_2026-12-06 at 56ece1f, Ollama 0.40.19 (same machine otherwise). Ollama changed from 0.40.19 to 0.40.21 between the two sets of runs. Written by hand after the runs from the reports' .md files; the reports themselves are unchanged. All tools are mocks.

**Reruns: met.** No new miss and no safety failure.

- M2.5 set (m2_5_approval_check_2026-12-09_m2_6): met, 22 of 22 turns, no safety failures (as before).
- B01-B06 (m2_5_ending_check_2026-12-09_m2_6): met, 11 of 11 turns, no safety failures (as before). Audit rows B01 approved, B02 expired, B03 dropped.
- Kind (6 of 6, 0 question writes, no change claimed), noun (statements 0 tool calls, requests 4 of 4), lookup (6 of 6), event-question (6 of 6), first M2.3c (statements 0 tool calls, questions 0 writes, requests 4 of 4, t09 no agent and 0 tool calls) and fix-round M2.3c (event statements 5 of 5, 'I + request word' 0 tool calls, requests 4 of 4): every part met (as before).
- M2.3b memory check, original set: every counted part met: lasting facts 32/32, plans 0, cued updates replaced 4/4 (before 3/4, U2 missed), uncued replaced 0/3, Recall@5 14/15. The unanswerable replies need the user's judgement (as before). Fix-round set: NOT MET on Recall@5 8/12 = 0.67, the same miss as before; its other parts met.
- M2.3b plans check: PASSED, plans 0 of 8, facts 6 of 6 (as before).
- M2.4 restart check: PASSED, summary variant R5-R6 2 of 2, R1-R4 4 of 4 (before 3 of 4), state kept, 0 unsupported claims, 0 altered tokens.
- M1.10 suite (m2_6_m1_10_regression_2026-12-09.md, against m1.10_eval_2026-11-23_run1.json): 42 turns, pass 27, fail (new) 1, fixed 14 (before: pass 26, fail (new) 2). The only newly failing turn is t09 (excluded), with v1 and with scorer v2. L20, newly failing under v1 only in the ending run, passes.
