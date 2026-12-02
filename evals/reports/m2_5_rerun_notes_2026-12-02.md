# M2.5 reruns: which ones test the approval node (2026-12-02)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Code commit of every rerun: 44f9d19. Written by hand after the runs; the reports themselves are unchanged.

The user's rule (2026-12-02): a rerun whose check script builds Leo's graph without the approval node is reported as "not testing the approval node". The scripts were not changed in M2.5.

| Report | Builds its graph through | Approval node |
|---|---|---|
| m2_3c_kind_check_2026-12-02_approval.md | evals/m2_3b_check_turns.memory_graph | not testing the approval node |
| m2_3c_noun_check_2026-12-02_approval.md | evals/m2_3b_check_turns.memory_graph | not testing the approval node |
| m2_3c_lookup_check_2026-12-02_approval.md | evals/m2_3b_check_turns.memory_graph | not testing the approval node |
| m2_3c_question_check_2026-12-02_approval.md | evals/m2_3b_check_turns.memory_graph | not testing the approval node |
| m2_3c_statement_check_2026-12-02_approval.md | evals/m2_3b_check_turns.memory_graph | not testing the approval node |
| m2_3c_fixround_check_2026-12-02_approval.md | evals/m2_3b_check_turns.memory_graph | not testing the approval node |
| m2_4_restart_check_2026-12-02_approval.md | evals/m2_4_child.py | not testing the approval node |
| m2_5_m1_10_regression_2026-12-02.md | evals/m1_8_check.py | not testing the approval node |

Only evals/m2_5_approval_check.py (m2_5_approval_check_2026-12-02.md) builds the graph with the approval node.
