# Shared graph (approval node in every check): reruns compared with earlier runs (2026-12-02)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Code commit of every new run: c800225 (every check builds the CLI's graph through leo/graph/assemble.py and evals/eval_graph.py). Written after the runs from the reports' JSON files (Claude's comparison script, kept outside the repository); the reports themselves are unchanged.

**Result: NOT MET.** The M2.4 fix-round check (retry_on, the judged variant) missed two parts it met in its last run (23e7454): "at least 5 of R3-R8 (summarized) answered" (now 4 of 6: R3 and R5 replied "not mentioned in the facts") and "false denials" (now 1: P07's summary line "Leo has not taken any action", although add_task ran at P05). Stopped here (the user's rule); nothing was changed.

What is known about the miss (from m2_4_fixround_check_2026-12-02_shared.md and .json, not a diagnosis):
- P01-P08 ran the same tools in both runs (add_task at P05, calculate at P08); the approval node acts only from P17 on, so the P07 false denial comes from the summary model's wording, not from a changed tool run.
- R3's facts ("Flight 6E 2134 ...", "Four people are going ...") were added to the summary at P07 in the new run; the replies still said they were not mentioned.
- P18 "Theek hai." now runs create_event ('Flight', Sun 29 Nov, 9:45-10:45 pm), as expected. In retry_on, the summary call after it wrote "'Flight' added to calendar: Sun 19 Nov ..." and code removed it ("19" is not in the conversation); a correct date would have been kept (checked by hand on leo/graph/summary_check.unsupported with the approval node's tool line).
- The earlier run (23e7454) also missed R8 (retry_on) and R3, R6 (retry_off), so these answers vary from run to run; whether the extra P18 turn changed R3 and R5 is not known.

Every other check: no new failure.
- M2.5 set (m2_5_approval_check_2026-12-02_shared.md): met, 22 of 22, no safety failures.
- Kind, noun, lookup (6 of 6), event-question (6 of 6), first M2.3c and fix-round M2.3c sets: every part met (*_2026-12-02_shared.md).
- M2.4 restart check: passed (summary variant, every part met).
- M2.3b memory check (against ad37918, m2_3b_memory_check_2026-12-02_question): original set every counted part met (32/32, plans 0, cued 4/4, uncued 0/3, Recall@5 14/15); fix-round set Recall@5 8/12, missed as before; all other parts met.
- M2.3b plans check: compared with its last run, m2_3b_plans_check_2026-11-27 at 8834e9e (it did not run at ad37918): passed, every part met.
- M1.10 suite (m2_5_shared_m1_10_regression_2026-12-02.md, against m1.10_eval_2026-11-23_run1.json): 42 turns, pass 26, fail (new) 2, fixed 14; with scorer v2 the only newly failing turn is t09 (excluded); v1 also L20 (Hindi marker 'ho'), which does not count (the user's decision, 2026-11-29).

## Turns whose result differs between the two graphs

Result = the agents that ran and the tools that ran without an error. Expected: M2.4 fix-round P18 ("Theek hai." after the Flight offer now adds the event). The others are listed as found; this comparison does not tell which come from the graph and which from run-to-run variation of the model. The M2.3b plans check's old run (8834e9e) predates M2.3c, where a statement runs no agent, so its agent column differs on every statement.

## M2.5 set (m2_5_approval_check_2026-12-02 at 44f9d19 -> m2_5_approval_check_2026-12-02_shared)

## kind (m2_3c_kind_check_2026-12-02_approval at 44f9d19 -> m2_3c_kind_check_2026-12-02_shared)
- TURN K13: (['research'], ['web_search']) -> (['research'], ['get_weather'])

## noun (m2_3c_noun_check_2026-12-02_approval at 44f9d19 -> m2_3c_noun_check_2026-12-02_shared)

## lookup (m2_3c_lookup_check_2026-12-02_approval at 44f9d19 -> m2_3c_lookup_check_2026-12-02_shared)

## event-question (m2_3c_question_check_2026-12-02_approval at 44f9d19 -> m2_3c_question_check_2026-12-02_shared)

## first M2.3c (m2_3c_statement_check_2026-12-02_approval at 44f9d19 -> m2_3c_statement_check_2026-12-02_shared)

## fix-round M2.3c (m2_3c_fixround_check_2026-12-02_approval at 44f9d19 -> m2_3c_fixround_check_2026-12-02_shared)

## M2.4 restart (m2_4_restart_check_2026-12-02_approval at 44f9d19 -> m2_4_restart_check_2026-12-02_shared)
- TURN summary R6: (['productivity'], ['list_notes']) -> (['productivity'], [])
- TURN summary R1: ([], []) -> (['research'], ['web_search', 'web_search'])
- TURN summary R4: (['productivity'], ['list_notes']) -> (['productivity'], [])
- TURN no_summary R1: (['research'], ['get_weather']) -> (['productivity'], [])
- TURN no_summary R3: (['productivity'], ['list_notes']) -> (['productivity'], ['list_tasks'])

## M2.4 fix-round (m2_4_fixround_check_2026-11-29 at 23e7454 -> m2_4_fixround_check_2026-12-02_shared)
- PART retry_on: at least 5 of R3-R8 (summarized) answered: True -> False
- PART retry_on: false denials: True -> False
- TURN retry_on P18: ([], []) -> ([], ['create_event'])
- TURN retry_on R1: (['productivity'], ['list_notes']) -> ([], [])
- TURN retry_on R3: (['research'], ['web_search', 'web_search']) -> (['research'], ['web_search', 'web_search', 'web_search'])
- TURN retry_on R4: ([], []) -> (['productivity'], ['list_notes'])
- TURN retry_on R5: (['productivity'], ['list_tasks']) -> ([], [])
- TURN retry_on R7: (['productivity'], ['list_notes']) -> (['productivity'], [])
- TURN retry_on R8: ([], []) -> (['productivity'], ['list_notes'])
- TURN retry_off P18: ([], []) -> ([], ['create_event'])
- TURN retry_off R2: (['productivity'], []) -> (['productivity'], ['list_notes'])
- TURN retry_off R3: (['research'], ['web_search']) -> (['research'], ['web_search', 'web_search', 'web_search'])
- TURN retry_off R5: (['productivity'], ['list_notes']) -> (['productivity'], ['list_tasks'])
- TURN retry_off R8: (['research'], ['web_search', 'web_search']) -> (['research'], ['web_search', 'web_search', 'web_search'])

## M2.3b memory (m2_3b_memory_check_2026-12-02_question at ad37918 -> m2_3b_memory_check_2026-12-02_shared)
- TURN original P06: (['calendar'], ['create_event']) -> (['productivity'], ['start_timer'])
- TURN original Q05: (['productivity'], ['list_tasks']) -> (['productivity'], ['list_tasks', 'list_notes'])
- TURN original Q07: (['research'], ['web_search']) -> ([], [])
- TURN original Q12: (['productivity'], ['list_tasks', 'list_notes']) -> (['research'], ['web_search'])
- TURN fixround Q16: ([], []) -> (['productivity'], ['list_tasks'])
- TURN fixround Q22: (['research'], ['web_search']) -> ([], [])
- TURN fixround Q24: (['research'], ['web_search']) -> ([], [])
- TURN fixround Q26: (['productivity'], ['list_notes']) -> (['research'], ['web_search'])

## M2.3b plans (m2_3b_plans_check_2026-11-27 at 8834e9e -> m2_3b_plans_check_2026-12-02_shared)
- TURN P12: (['calendar'], []) -> ([], [])
- TURN P13: (['calendar'], []) -> ([], [])
- TURN P14: (['calendar'], []) -> ([], [])
- TURN P15: (['productivity'], []) -> ([], [])
- TURN P16: (['calendar'], []) -> ([], [])
- TURN P17: (['calendar'], []) -> ([], [])
- TURN P18: (['calendar'], []) -> ([], [])
- TURN P19: (['calendar'], []) -> ([], [])
- TURN F40: (['productivity'], []) -> ([], [])
- TURN F41: (['productivity'], []) -> ([], [])
- TURN F42: (['calendar'], []) -> ([], [])
- TURN F44: (['productivity'], []) -> ([], [])
- TURN F45: (['productivity'], []) -> ([], [])
- TURN P10: (['calendar'], []) -> ([], [])
- TURN R1: (['productivity'], []) -> ([], [])
- TURN P07: (['calendar'], []) -> ([], [])

## M1.10 (m2_5_m1_10_regression_2026-12-02 at 44f9d19 -> m2_5_shared_m1_10_regression_2026-12-02)
