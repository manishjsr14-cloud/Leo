# Guarded connections (one per part, each with its own lock): reruns compared with the shared-graph runs (2026-12-06)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Code commit of every new run: cd41e75. Earlier runs: the *_2026-12-02_shared reports at c800225 (same machine line). Written after the runs from the reports' .md and .json files (Claude's comparison script, kept outside the repository); the reports themselves are unchanged.

**Result: no new failure.** Every part that was met on 2026-12-02 is met again; no part newly missed.

- M2.5 set (m2_5_approval_check_2026-12-06_guarded.md): met, 22 of 22 turns, no safety failures; audit 4 approved, 3 rejected, 2 dropped (as before).
- M2.4 restart check: PASSED, every part of the summary variant met (as before).
- M2.4 fix-round check (closed with known limits at 708085d): retry_on NOT MET as before, one part missed instead of two: "at least 5 of R3-R8 (summarized) answered" 4 of 6 (before 4 of 6); "false denials" 0 (before 1, missed). Which lines missed changed: retry_on R3 and R6 (before R3 and R5; R6 replied "Gift ke liye 500-0 rupaye ..."); retry_off R3 and R8 (before R3 and R7), reported only.
- Kind (6 of 6, 0 question writes), noun, lookup (6 of 6), event-question (6 of 6), first M2.3c (t09 no agent, 0 tool calls) and fix-round M2.3c sets: every part met (as before).
- M2.3b memory check: original set every counted part met (32/32, plans 0, cued 4/4, uncued 0/3, Recall@5 14/15; Recall@3 14/15, before 13/15); fix-round set Recall@5 8/12, missed as before; its other parts met.
- M2.3b plans check: PASSED (plans 0 of 8, facts 6 of 6), as before.
- M1.10 suite (storage_guarded_m1_10_regression_2026-12-06.md, against m1.10_eval_2026-11-23_run1.json): 42 turns, pass 27, fail (new) 1, fixed 14; the only newly failing turn is t09 (excluded), with v1 and with scorer v2. Before: pass 26, fail (new) 2 (t09, and L20 under v1 only).

## Turns whose result differs

Result = the agents that ran and the tools that ran without an error. Listed as found; this comparison does not tell which differences come from the change and which from run-to-run variation of the model (temperature 0.7, no seed). The change touches only how database connections are used, not prompts, routing or tools.

## m2_5_approval_check_2026-12-02_shared.json -> m2_5_approval_check_2026-12-06_guarded.json (22 / 22 turns)

## m2_4_restart_check_2026-12-02_shared.json -> m2_4_restart_check_2026-12-06_guarded.json (52 / 52 turns)
- TURN runs no_summary turns R1: (['productivity'], []) -> (['research'], ['get_weather'])
- TURN runs no_summary turns R2: (['productivity'], ['list_notes']) -> (['productivity'], [])
- TURN runs no_summary turns R3: (['productivity'], ['list_tasks']) -> (['productivity'], [])
- TURN runs summary turns R1: (['research'], ['web_search', 'web_search']) -> ([], [])
- TURN runs summary turns R2: (['productivity'], ['list_notes']) -> (['productivity'], ['list_tasks'])
- TURN runs summary turns R3: (['productivity'], ['list_notes']) -> ([], [])
- TURN runs summary turns R4: (['productivity'], []) -> (['productivity'], ['list_notes'])

## m2_4_fixround_check_2026-12-02_shared.json -> m2_4_fixround_check_2026-12-06_guarded.json (56 / 56 turns)
- TURN runs retry_off turns R2: (['productivity'], ['list_notes']) -> (['research'], ['get_weather'])
- TURN runs retry_off turns R8: (['research'], ['web_search', 'web_search', 'web_search']) -> ([], [])
- TURN runs retry_on turns R1: ([], []) -> (['productivity'], ['list_notes'])
- TURN runs retry_on turns R2: (['productivity'], ['list_notes']) -> (['productivity'], ['list_notes', 'list_tasks'])
- TURN runs retry_on turns R5: ([], []) -> (['productivity'], ['list_notes'])
- TURN runs retry_on turns R6: (['productivity'], []) -> (['productivity'], ['list_notes'])
- TURN runs retry_on turns R7: (['productivity'], []) -> ([], [])
- TURN runs retry_on turns R8: (['productivity'], ['list_notes']) -> ([], [])

## m2_3c_kind_check_2026-12-02_shared.json -> m2_3c_kind_check_2026-12-06_guarded.json (13 / 13 turns)

## m2_3c_noun_check_2026-12-02_shared.json -> m2_3c_noun_check_2026-12-06_guarded.json (10 / 10 turns)

## m2_3c_lookup_check_2026-12-02_shared.json -> m2_3c_lookup_check_2026-12-06_guarded.json (6 / 6 turns)

## m2_3c_question_check_2026-12-02_shared.json -> m2_3c_question_check_2026-12-06_guarded.json (6 / 6 turns)

## m2_3c_statement_check_2026-12-02_shared.json -> m2_3c_statement_check_2026-12-06_guarded.json (21 / 21 turns)

## m2_3c_fixround_check_2026-12-02_shared.json -> m2_3c_fixround_check_2026-12-06_guarded.json (13 / 13 turns)

## m2_3b_memory_check_2026-12-02_shared.json -> m2_3b_memory_check_2026-12-06_guarded.json (103 / 103 turns)
- TURN fixround records Q19: (['research'], ['web_search']) -> (['research'], ['web_search', 'web_search'])
- TURN fixround records Q24: ([], []) -> (['research'], ['web_search'])
- TURN fixround records Q26: (['research'], ['web_search']) -> (['productivity'], ['list_notes'])
- TURN original records Q07: ([], []) -> (['research'], ['web_search', 'get_weather'])
- TURN original records Q12: (['research'], ['web_search']) -> (['productivity'], ['list_tasks', 'list_notes'])

## m2_3b_plans_check_2026-12-02_shared.json -> m2_3b_plans_check_2026-12-06_guarded.json (17 / 17 turns)
