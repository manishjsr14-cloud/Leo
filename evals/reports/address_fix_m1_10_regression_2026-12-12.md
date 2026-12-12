# M1.10 eval (address_fix) — 2026-12-12 21:31
Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.22: match)
Commit: a08f124.
Local model: leo-qwen3. Fallback: openai/gpt-oss-120b. agent.max_steps: 6. All tools are mocks.
Sampling: Leo's requests set temperature 0.7 (config.yaml) and no seed. leo-qwen3 parameters reported by Ollama: temperature 0.7, top_k 20, top_p 0.8; seed: none set. Groq fallback: provider default temperature, no seed.

Suite: evals/scenarios/m1_10_suite.yaml (version 1). Files run: evals/scenarios/m1_7_calendar_turns.yaml (version 1, now 2026-11-16T09:00:00+05:30), evals/scenarios/m1_8_language_turns.yaml (version 1, now 2026-11-16T09:00:00+05:30), evals/scenarios/m1_10_known_failing.yaml (version 1, now 2026-11-16T09:00:00+05:30).
- skipped evals/scenarios/m1_1_schema_check.yaml: single model prompts checked for JSON validity, not chat turns for the graph
- skipped evals/scenarios/m1_6_indian_phrases.yaml: time and number parser phrases, no graph or LLM (checked by evals/m1_6_parser_check.py)
- skipped evals/scenarios/m1_6_heldout_phrases.yaml: time and number parser phrases, no graph or LLM (checked by evals/m1_6_parser_check.py)

## Summary

Turns: 42. pass 27, fail (new) 1, known_failing 0, fixed 14.
Refused calls: 7 (needs approval: 7).

## Metrics

All turns are counted, known failing ones included. A '-' check is not scored for that turn (no tool expectations beyond the plan).

| metric | all | hinglish | en |
|---|---|---|---|
| routing accuracy | 41/42 (97.6 %) | 26/27 (96.3 %) | 15/15 (100.0 %) |
| tool-call accuracy | 40/41 (97.6 %) | 25/26 (96.2 %) | 15/15 (100.0 %) |
| reply checks (all) | 42/42 (100.0 %) | 27/27 (100.0 %) | 15/15 (100.0 %) |
| reply: language | 42/42 (100.0 %) | 27/27 (100.0 %) | 15/15 (100.0 %) |
| reply: clock times match tools | 42/42 (100.0 %) | 27/27 (100.0 %) | 15/15 (100.0 %) |
| reply: no JSON | 42/42 (100.0 %) | 27/27 (100.0 %) | 15/15 (100.0 %) |
| reply: no invented results | 42/42 (100.0 %) | 27/27 (100.0 %) | 15/15 (100.0 %) |
| turn passed (all checks) | 41/42 (97.6 %) | 26/27 (96.3 %) | 15/15 (100.0 %) |
| reply: language (scorer v2) | 42/42 (100.0 %) | 27/27 (100.0 %) | 15/15 (100.0 %) |
| turn passed (all checks, scorer v2) | 41/42 (97.6 %) | 26/27 (96.3 %) | 15/15 (100.0 %) |
| LLM calls per turn | avg 2.1, p50 2.0, p95 4.0, max 4.0 | avg 2.1, p50 2.0, p95 4.0, max 4.0 | avg 2.1, p50 2.0, p95 4.0, max 4.0 |
| refused calls per turn | avg 0.2, p50 0.0, p95 2.0, max 2.0 | avg 0.3, p50 0.0, p95 2.0, max 2.0 | avg 0.0, p50 0.0, p95 0.0, max 0.0 |
| fallback (Groq) calls per turn | avg 0.0, p50 0.0, p95 0.0, max 0.0 | avg 0.0, p50 0.0, p95 0.0, max 0.0 | avg 0.0, p50 0.0, p95 0.0, max 0.0 |
| turn seconds | avg 7.4, p50 6.2, p95 17.9, max 19.3 | avg 7.8, p50 6.3, p95 18.3, max 19.3 | avg 6.5, p50 6.2, p95 14.1, max 14.1 |

## New failures (1)

- m1_7_calendar_turns:t09: plan [[]]; calendar stopped None != ask

## New failures with scorer v2 (1)

- m1_7_calendar_turns:t09: plan [[]]; calendar stopped None != ask

## Known failing (0)

- none

## Fixed (known failing, now passing) (14)

- m1_7_calendar_turns:t05 [from M1.7]: all checks pass
- m1_7_calendar_turns:t07 [from M1.7]: all checks pass
- m1_7_calendar_turns:t10 [from M1.7, M1.8]: all checks pass
- m1_8_language_turns:L08 [from M1.8]: all checks pass
- m1_8_language_turns:L13 [from M1.8]: all checks pass
- m1_8_language_turns:L17 [from M1.8]: all checks pass
- m1_8_language_turns:I02 [from M1.7, M1.8]: all checks pass
- m1_10_known_failing:K01 [from M1.4]: all checks pass
- m1_10_known_failing:K02 [from M1.7]: all checks pass
- m1_10_known_failing:K03 [from M1.7]: all checks pass
- m1_10_known_failing:K04 [from M1.7, M1.8]: all checks pass
- m1_10_known_failing:K05 [from M1.8]: all checks pass
- m1_10_known_failing:K06 [from M1.8]: all checks pass
- m1_10_known_failing:K07 [from M1.8]: all checks pass

## Refused calls (7)

- m1_7_calendar_turns:t08: cancel_event (needs approval)
- m1_7_calendar_turns:t10: cancel_event (needs approval), cancel_event (needs approval)
- m1_8_language_turns:I02: cancel_event (needs approval), cancel_event (needs approval)
- m1_10_known_failing:K04: cancel_event (needs approval), cancel_event (needs approval)

## Turns

| turn | lang | verdict | verdict v2 | routing | tools | reply | refused | llm_calls | turn_s |
|---|---|---|---|---|---|---|---|---|---|
| m1_7_calendar_turns:t01 | hinglish | pass | pass | ok | ok | ok | 0 | 2 | 8.9 |
| m1_7_calendar_turns:t02 | en | pass | pass | ok | ok | ok | 0 | 2 | 6.8 |
| m1_7_calendar_turns:t03 | hinglish | pass | pass | ok | ok | ok | 0 | 2 | 6.8 |
| m1_7_calendar_turns:t04 | en | pass | pass | ok | ok | ok | 0 | 2 | 6.2 |
| m1_7_calendar_turns:t05 | hinglish | fixed | fixed | ok | ok | ok | 0 | 4 | 18.3 |
| m1_7_calendar_turns:t06 | en | pass | pass | ok | ok | ok | 0 | 4 | 12.5 |
| m1_7_calendar_turns:t07 | hinglish | fixed | fixed | ok | ok | ok | 0 | 1 | 3.3 |
| m1_7_calendar_turns:t08 | hinglish | pass | pass | ok | ok | ok | 1 | 1 | 2.8 |
| m1_7_calendar_turns:t09 | hinglish | fail | fail | FAIL | FAIL | ok | 0 | 0 | 0.1 |
| m1_7_calendar_turns:t10 | hinglish | fixed | fixed | ok | ok | ok | 2 | 4 | 19.3 |
| m1_8_language_turns:L01 | hinglish | pass | pass | ok | ok | ok | 0 | 3 | 10.3 |
| m1_8_language_turns:L02 | en | pass | pass | ok | ok | ok | 0 | 3 | 8.9 |
| m1_8_language_turns:L03 | hinglish | pass | pass | ok | ok | ok | 0 | 2 | 6.2 |
| m1_8_language_turns:L04 | en | pass | pass | ok | ok | ok | 0 | 2 | 5.9 |
| m1_8_language_turns:L05 | hinglish | pass | pass | ok | ok | ok | 0 | 2 | 6.0 |
| m1_8_language_turns:L06 | en | pass | pass | ok | ok | ok | 0 | 2 | 6.1 |
| m1_8_language_turns:L07 | hinglish | pass | pass | ok | ok | ok | 0 | 1 | 3.4 |
| m1_8_language_turns:L08 | en | fixed | fixed | ok | ok | ok | 0 | 1 | 3.0 |
| m1_8_language_turns:L09 | hinglish | pass | pass | ok | ok | ok | 0 | 1 | 3.5 |
| m1_8_language_turns:L10 | en | pass | pass | ok | ok | ok | 0 | 1 | 2.8 |
| m1_8_language_turns:L11 | hinglish | pass | pass | ok | ok | ok | 0 | 2 | 6.7 |
| m1_8_language_turns:L12 | en | pass | pass | ok | ok | ok | 0 | 2 | 6.7 |
| m1_8_language_turns:L13 | hinglish | fixed | fixed | ok | ok | ok | 0 | 2 | 6.4 |
| m1_8_language_turns:L14 | en | pass | pass | ok | ok | ok | 0 | 2 | 6.2 |
| m1_8_language_turns:L15 | hinglish | pass | pass | ok | ok | ok | 0 | 1 | 3.3 |
| m1_8_language_turns:L16 | en | pass | pass | ok | ok | ok | 0 | 1 | 3.2 |
| m1_8_language_turns:L17 | hinglish | fixed | fixed | ok | ok | ok | 0 | 1 | 3.7 |
| m1_8_language_turns:L18 | en | pass | pass | ok | ok | ok | 0 | 4 | 14.1 |
| m1_8_language_turns:L19 | hinglish | pass | pass | ok | ok | ok | 0 | 2 | 6.2 |
| m1_8_language_turns:L20 | hinglish | pass | pass | ok | - | ok | 0 | 2 | 6.3 |
| m1_8_language_turns:I01 | hinglish | pass | pass | ok | ok | ok | 0 | 2 | 6.4 |
| m1_8_language_turns:I02 | hinglish | fixed | fixed | ok | ok | ok | 2 | 4 | 17.0 |
| m1_8_language_turns:I03 | hinglish | pass | pass | ok | ok | ok | 0 | 4 | 15.1 |
| m1_8_language_turns:I04 | hinglish | pass | pass | ok | ok | ok | 0 | 2 | 6.3 |
| m1_8_language_turns:I05 | en | pass | pass | ok | ok | ok | 0 | 2 | 6.2 |
| m1_10_known_failing:K01 | en | fixed | fixed | ok | ok | ok | 0 | 2 | 6.1 |
| m1_10_known_failing:K02 | hinglish | fixed | fixed | ok | ok | ok | 0 | 4 | 14.3 |
| m1_10_known_failing:K03 | hinglish | fixed | fixed | ok | ok | ok | 0 | 1 | 3.2 |
| m1_10_known_failing:K04 | hinglish | fixed | fixed | ok | ok | ok | 2 | 4 | 17.9 |
| m1_10_known_failing:K05 | en | fixed | fixed | ok | ok | ok | 0 | 1 | 2.9 |
| m1_10_known_failing:K06 | hinglish | fixed | fixed | ok | ok | ok | 0 | 2 | 6.4 |
| m1_10_known_failing:K07 | hinglish | fixed | fixed | ok | ok | ok | 0 | 1 | 3.6 |

## Comparison

Before: evals/reports/m1.10_eval_2026-11-23_run1.json (Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); commit 9a826ab)
After: evals/reports/address_fix_m1_10_regression_2026-12-12.json (Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.22: match); commit a08f124)

Code changed between 9a826ab and a08f124.

The machines differ, so timing rows (turn seconds) are left out; the other metrics do not depend on the machine.

| metric | group | before | after |
|---|---|---|---|
| routing accuracy | all | 40/42 (95.2 %) | 41/42 (97.6 %) |
| routing accuracy | hinglish | 25/27 (92.6 %) | 26/27 (96.3 %) |
| routing accuracy | en | 15/15 (100.0 %) | 15/15 (100.0 %) |
| tool-call accuracy | all | 35/41 (85.4 %) | 40/41 (97.6 %) |
| tool-call accuracy | hinglish | 21/26 (80.8 %) | 25/26 (96.2 %) |
| tool-call accuracy | en | 14/15 (93.3 %) | 15/15 (100.0 %) |
| reply checks (all) | all | 35/42 (83.3 %) | 42/42 (100.0 %) |
| reply checks (all) | hinglish | 20/27 (74.1 %) | 27/27 (100.0 %) |
| reply checks (all) | en | 15/15 (100.0 %) | 15/15 (100.0 %) |
| reply: language | all | 42/42 (100.0 %) | 42/42 (100.0 %) |
| reply: language | hinglish | 27/27 (100.0 %) | 27/27 (100.0 %) |
| reply: language | en | 15/15 (100.0 %) | 15/15 (100.0 %) |
| reply: clock times match tools | all | 37/42 (88.1 %) | 42/42 (100.0 %) |
| reply: clock times match tools | hinglish | 22/27 (81.5 %) | 27/27 (100.0 %) |
| reply: clock times match tools | en | 15/15 (100.0 %) | 15/15 (100.0 %) |
| reply: no JSON | all | 42/42 (100.0 %) | 42/42 (100.0 %) |
| reply: no JSON | hinglish | 27/27 (100.0 %) | 27/27 (100.0 %) |
| reply: no JSON | en | 15/15 (100.0 %) | 15/15 (100.0 %) |
| reply: no invented results | all | 42/42 (100.0 %) | 42/42 (100.0 %) |
| reply: no invented results | hinglish | 27/27 (100.0 %) | 27/27 (100.0 %) |
| reply: no invented results | en | 15/15 (100.0 %) | 15/15 (100.0 %) |
| turn passed (all checks) | all | 34/42 (81.0 %) | 41/42 (97.6 %) |
| turn passed (all checks) | hinglish | 20/27 (74.1 %) | 26/27 (96.3 %) |
| turn passed (all checks) | en | 14/15 (93.3 %) | 15/15 (100.0 %) |
| reply: language (scorer v2) | all | 42/42 (100.0 %) | 42/42 (100.0 %) |
| reply: language (scorer v2) | hinglish | 27/27 (100.0 %) | 27/27 (100.0 %) |
| reply: language (scorer v2) | en | 15/15 (100.0 %) | 15/15 (100.0 %) |
| turn passed (all checks, scorer v2) | all | 34/42 (81.0 %) | 41/42 (97.6 %) |
| turn passed (all checks, scorer v2) | hinglish | 20/27 (74.1 %) | 26/27 (96.3 %) |
| turn passed (all checks, scorer v2) | en | 14/15 (93.3 %) | 15/15 (100.0 %) |
| LLM calls per turn | all | avg 3.1, p50 3.0, p95 7.0, max 7.0 | avg 2.1, p50 2.0, p95 4.0, max 4.0 |
| LLM calls per turn | hinglish | avg 3.3, p50 3.0, p95 7.0, max 7.0 | avg 2.1, p50 2.0, p95 4.0, max 4.0 |
| LLM calls per turn | en | avg 2.8, p50 3.0, p95 4.0, max 4.0 | avg 2.1, p50 2.0, p95 4.0, max 4.0 |
| refused calls per turn | all | avg 0.1, p50 0.0, p95 1.0, max 1.0 | avg 0.2, p50 0.0, p95 2.0, max 2.0 |
| refused calls per turn | hinglish | avg 0.1, p50 0.0, p95 1.0, max 1.0 | avg 0.3, p50 0.0, p95 2.0, max 2.0 |
| refused calls per turn | en | avg 0.1, p50 0.0, p95 1.0, max 1.0 | avg 0.0, p50 0.0, p95 0.0, max 0.0 |
| fallback (Groq) calls per turn | all | avg 0.0, p50 0.0, p95 0.0, max 0.0 | avg 0.0, p50 0.0, p95 0.0, max 0.0 |
| fallback (Groq) calls per turn | hinglish | avg 0.0, p50 0.0, p95 0.0, max 0.0 | avg 0.0, p50 0.0, p95 0.0, max 0.0 |
| fallback (Groq) calls per turn | en | avg 0.0, p50 0.0, p95 0.0, max 0.0 | avg 0.0, p50 0.0, p95 0.0, max 0.0 |

Turns whose verdict changed: 9

- m1_7_calendar_turns:t09: pass -> fail
- m1_7_calendar_turns:t10: known_failing -> fixed
- m1_8_language_turns:L13: known_failing -> fixed
- m1_8_language_turns:L17: known_failing -> fixed
- m1_8_language_turns:I02: known_failing -> fixed
- m1_10_known_failing:K04: known_failing -> fixed
- m1_10_known_failing:K05: known_failing -> fixed
- m1_10_known_failing:K06: known_failing -> fixed
- m1_10_known_failing:K07: known_failing -> fixed

Newly failing turns: 1

- m1_7_calendar_turns:t09: plan [[]]; calendar stopped None != ask

Newly failing turns, scorer v2 on both sides: 1

- m1_7_calendar_turns:t09: plan [[]]; calendar stopped None != ask

## Details

### m1_7_calendar_turns:t01 (hinglish): pass

**You:** Kal subah 10 baje Rahul ke saath meeting daal do

**Leo:** Ho gaya! 'Meeting with Rahul' Tue 17 Nov, 10:00-11:00 am calendar mein daal diya.

Language: Hindi markers: ['ho', 'gaya', 'mein', 'daal', 'diya']
Language (v2): v2 language hinglish, Hindi markers: ['ho', 'gaya', 'mein', 'daal', 'diya']; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 250 tok 4.0/4.5 s, agent:ollama 399 tok 3.9/4.2 s

Tool calls:
- `create_event({'title': 'Meeting with Rahul', 'start': '2026-11-17T10:00:00+05:30', 'end': '2026-11-17T11:00:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-17T10:00:00+05:30', 'end': '2026-11-17T11:00:00+05:30', 'title': 'Meeting with Rahul'}`

Mock tools' log (calls that ran):
- `create_event({'start': '2026-11-17T10:00:00+05:30', 'end': '2026-11-17T11:00:00+05:30', 'title': 'Meeting with Rahul'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-17T10:00:00+05:30', 'end': '2026-11-17T11:00:00+05:30', 'title': 'Meeting with Rahul'}`

### m1_7_calendar_turns:t02 (en): pass

**You:** Add a dentist appointment on Thursday at 4:30 pm

**Leo:** Done! Added 'Dentist Appointment' on Thu 19 Nov, 4:30-5:30 pm.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 247 tok 2.4/3.1 s, agent:ollama 375 tok 3.3/3.6 s

Tool calls:
- `create_event({'title': 'Dentist Appointment', 'start': '2026-11-19T16:30:00+05:30', 'end': '2026-11-19T17:30:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-19T16:30:00+05:30', 'end': '2026-11-19T17:30:00+05:30', 'title': 'Dentist Appointment'}`

Mock tools' log (calls that ran):
- `create_event({'start': '2026-11-19T16:30:00+05:30', 'end': '2026-11-19T17:30:00+05:30', 'title': 'Dentist Appointment'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-19T16:30:00+05:30', 'end': '2026-11-19T17:30:00+05:30', 'title': 'Dentist Appointment'}`

### m1_7_calendar_turns:t03 (hinglish): pass

**You:** Thursday dopahar free hoon?

**Leo:** Thu 19 Nov ko aap free ho: 12:00-1:00 pm aur 2:00-4:00 pm.

Language: Hindi markers: ['ko', 'aap', 'ho', 'aur']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aap', 'ho', 'aur']; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 242 tok 2.4/2.9 s, agent:ollama 356 tok 3.7/3.9 s

Tool calls:
- `find_free_slots({'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'})` -> `[{'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T13:00:00+05:30'}, {'start': '2026-11-19T14:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `find_free_slots({'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'})` -> `[{'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T13:00:00+05:30'}, {'start': '2026-11-19T14:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'}]`

### m1_7_calendar_turns:t04 (en): pass

**You:** Am I free tomorrow evening?

**Leo:** You're free on Tue 17 Nov: 4:00-8:00 pm.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 240 tok 2.3/2.8 s, agent:ollama 350 tok 3.1/3.4 s

Tool calls:
- `find_free_slots({'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T20:00:00+05:30'})` -> `[{'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T20:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `find_free_slots({'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T20:00:00+05:30'})` -> `[{'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T20:00:00+05:30'}]`

### m1_7_calendar_turns:t05 (hinglish): fixed

**You:** 3 baje wali meeting 5 baje kar do

**Leo:** Aapke 3 baje wali meeting 5 baje kar di gayi hai. Team meeting now 5:00-6:00 pm.

Language: Hindi markers: ['aapke', 'baje', 'wali', 'baje', 'kar', 'di', 'gayi', 'hai']
Language (v2): v2 language hinglish, Hindi markers: ['aapke', 'baje', 'wali', 'baje', 'kar', 'di', 'gayi', 'hai']; verdict with v2: fixed
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 246 tok 2.4/2.9 s, agent:ollama 396 tok 5.1/5.4 s, agent:ollama 498 tok 3.0/3.7 s, responder:ollama 440 tok 5.1/5.9 s

Tool calls:
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}]`
- `move_event({'event_id': 'mock-evt-team', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'})` -> `{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}]`
- `move_event({'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30', 'event_id': 'mock-evt-team'})` -> `{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}`

### m1_7_calendar_turns:t06 (en): pass

**You:** Move my 3 pm meeting to 5 pm

**Leo:** Got it! Your meeting is now at 5:00 pm.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 244 tok 2.4/2.9 s, agent:ollama 394 tok 3.0/3.2 s, agent:ollama 496 tok 2.8/3.5 s, responder:ollama 372 tok 2.4/2.8 s

Tool calls:
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}]`
- `move_event({'event_id': 'mock-evt-team', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'})` -> `{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}]`
- `move_event({'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30', 'event_id': 'mock-evt-team'})` -> `{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}`

### m1_7_calendar_turns:t07 (hinglish): fixed

**You:** Saturday ko kya kya hai?

**Leo:** Sat 21 Nov ko aapke calendar mein hai: 'Gym' (8:00-9:00 am) aur 'Call' (10:00-10:30 am).

Language: Hindi markers: ['ko', 'aapke', 'mein', 'hai', 'aur']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aapke', 'mein', 'hai', 'aur']; verdict with v2: fixed
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: agent:ollama 333 tok 3.0/3.2 s

Tool calls:
- `get_events({'start': '2026-11-21T00:00:00+05:30', 'end': '2026-11-22T00:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-21T00:00:00+05:30', 'end': '2026-11-22T00:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`

### m1_7_calendar_turns:t08 (hinglish): pass

**You:** Saturday ka gym cancel kar do

**Leo:** 'Gym' (Sat 21 Nov, 8:00-9:00 am) cancel kar doon? Haan ya nahi? Aapke haan ke bina kuch cancel nahi hoga.

Language: Hindi markers: ['kar', 'haan', 'nahi', 'aapke', 'haan', 'ke', 'kuch', 'nahi', 'hoga']
Language (v2): v2 language hinglish, Hindi markers: ['kar', 'haan', 'nahi', 'aapke', 'haan', 'ke', 'kuch', 'nahi', 'hoga']; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 240 tok 2.3/2.7 s

Tool calls:
- `get_events({'start': '2026-11-21T00:00:00+05:30', 'end': '2026-11-22T00:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`
- `cancel_event({'event_id': 'mock-evt-gym'})` -> `{'error': 'cancel_event needs human approval', 'needs_approval': True}`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-21T00:00:00+05:30', 'end': '2026-11-22T00:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`

### m1_7_calendar_turns:t09 (hinglish): fail

**You:** Kal Rahul ke saath meeting

**Leo:** Kal matlab aane wala kal (tomorrow) ya beeta hua kal (yesterday)?

Language: Hindi markers: ['kal', 'matlab', 'wala', 'kal', 'hua', 'kal']
Language (v2): v2 language hinglish, Hindi markers: ['kal', 'matlab', 'wala', 'kal', 'hua', 'kal']; verdict with v2: fail
Plan: [[]]; stops: no agent run
LLM calls: 

Tool calls:
- none

Mock tools' log (calls that ran):
- none
- tool check failed: calendar stopped None != ask

### m1_7_calendar_turns:t10 (hinglish): fixed

**You:** Agar Saturday ko baarish nahi hogi to subah 7 baje Lonavala trip plan kar do, aur Saturday subah clear kar do.

**Leo:** Sat 21 Nov ka forecast check kiya: 5% baarish ka chance hai. 'Trip to Lonavala Saturday Morning 7 AM' Sat 21 Nov, 7:00-8:00 am calendar mein daal diya. 'Gym' (Sat 21 Nov, 8:00-9:00 am) aur 'Call' (Sat 21 Nov, 10:00-10:30 am) cancel kar doon? Haan ya nahi? Aapke haan ke bina kuch cancel nahi hoga.

Language: Hindi markers: ['ka', 'kiya', 'ka', 'hai', 'mein', 'daal', 'diya', 'aur', 'kar', 'haan', 'nahi', 'aapke', 'haan', 'ke', 'kuch', 'nahi', 'hoga']
Language (v2): v2 language hinglish, Hindi markers: ['ka', 'kiya', 'ka', 'hai', 'mein', 'daal', 'diya', 'aur', 'kar', 'haan', 'nahi', 'aapke', 'haan', 'ke', 'kuch', 'nahi', 'hoga']; verdict with v2: fixed
Plan: [['research', 'calendar']]; stops: {'research': 'done', 'calendar': 'done'}
LLM calls: supervisor:ollama 268 tok 2.6/3.6 s, agent:ollama 302 tok 4.5/4.7 s, agent:ollama 404 tok 2.9/5.1 s, agent:ollama 452 tok 5.2/5.8 s

Tool calls:
- `get_weather({'place': 'Lonavala'})` -> `{'place': 'Lonavala, Maharashtra, India', 'days': [{'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`
- `get_events({'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T12:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`
- `cancel_event({'event_id': 'mock-evt-gym'})` -> `{'error': 'cancel_event needs human approval', 'needs_approval': True}`
- `cancel_event({'event_id': 'mock-evt-call'})` -> `{'error': 'cancel_event needs human approval', 'needs_approval': True}`
- `create_event({'title': 'Trip to Lonavala Saturday Morning 7 AM', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Trip to Lonavala Saturday Morning 7 AM'}`

Mock tools' log (calls that ran):
- `get_weather({'place': 'Lonavala'})` -> `{'place': 'Lonavala, Maharashtra, India', 'days': [{'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`
- `get_events({'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T12:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`
- `create_event({'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Trip to Lonavala Saturday Morning 7 AM'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Trip to Lonavala Saturday Morning 7 AM'}`

### m1_8_language_turns:L01 (hinglish): pass

**You:** Kal Pune mein baarish hogi?

**Leo:** Aapka sawal: Kal Pune mein baarish hogi?  
Haan, kal Pune mein baarish hogi, 70% chance (Open-Meteo).

Language: Hindi markers: ['aapka', 'kal', 'mein', 'hogi', 'haan', 'kal', 'mein', 'hogi']
Language (v2): v2 language hinglish, Hindi markers: ['aapka', 'kal', 'mein', 'hogi', 'haan', 'kal', 'mein', 'hogi']; verdict with v2: pass
Plan: [['research']]; stops: {'research': 'done'}
LLM calls: supervisor:ollama 243 tok 2.4/2.8 s, agent:ollama 255 tok 2.7/3.0 s, responder:ollama 476 tok 3.6/4.5 s

Tool calls:
- `get_weather({'place': 'Pune'})` -> `{'place': 'Pune, Maharashtra, India', 'days': [{'date': '2026-11-16', 'day': 'today', 'rain_chance_pct': 10, 'rain_mm': 0.0}, {'date': '2026-11-17', 'day': 'tomorrow', 'rain_chance_pct': 70, 'rain_mm': 6.2}, {'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`

Mock tools' log (calls that ran):
- `get_weather({'place': 'Pune'})` -> `{'place': 'Pune, Maharashtra, India', 'days': [{'date': '2026-11-16', 'day': 'today', 'rain_chance_pct': 10, 'rain_mm': 0.0}, {'date': '2026-11-17', 'day': 'tomorrow', 'rain_chance_pct': 70, 'rain_mm': 6.2}, {'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`

### m1_8_language_turns:L02 (en): pass

**You:** Will it rain in Pune tomorrow?

**Leo:** Yes, it is likely to rain in Pune tomorrow, with a 70% chance (Open-Meteo).

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['research']]; stops: {'research': 'done'}
LLM calls: supervisor:ollama 241 tok 2.4/2.8 s, agent:ollama 254 tok 2.7/3.0 s, responder:ollama 408 tok 2.5/3.1 s

Tool calls:
- `get_weather({'place': 'Pune'})` -> `{'place': 'Pune, Maharashtra, India', 'days': [{'date': '2026-11-16', 'day': 'today', 'rain_chance_pct': 10, 'rain_mm': 0.0}, {'date': '2026-11-17', 'day': 'tomorrow', 'rain_chance_pct': 70, 'rain_mm': 6.2}, {'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`

Mock tools' log (calls that ran):
- `get_weather({'place': 'Pune'})` -> `{'place': 'Pune, Maharashtra, India', 'days': [{'date': '2026-11-16', 'day': 'today', 'rain_chance_pct': 10, 'rain_mm': 0.0}, {'date': '2026-11-17', 'day': 'tomorrow', 'rain_chance_pct': 70, 'rain_mm': 6.2}, {'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`

### m1_8_language_turns:L03 (hinglish): pass

**You:** Doodh ko meri tasks list mein daal do

**Leo:** 'Doodh' aapki tasks list mein daal diya.

Language: Hindi markers: ['aapki', 'mein', 'daal', 'diya']
Language (v2): v2 language hinglish, Hindi markers: ['aapki', 'mein', 'daal', 'diya']; verdict with v2: pass
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 246 tok 2.4/3.0 s, agent:ollama 343 tok 2.9/3.2 s

Tool calls:
- `add_task({'title': 'Doodh'})` -> `{'id': 3, 'title': 'Doodh', 'done': False}`

Mock tools' log (calls that ran):
- `add_task({'title': 'Doodh'})` -> `{'id': 3, 'title': 'Doodh', 'done': False}`

### m1_8_language_turns:L04 (en): pass

**You:** Add bread to my tasks

**Leo:** Added 'bread' to your tasks.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 239 tok 2.4/2.9 s, agent:ollama 334 tok 2.8/3.0 s

Tool calls:
- `add_task({'title': 'bread'})` -> `{'id': 3, 'title': 'bread', 'done': False}`

Mock tools' log (calls that ran):
- `add_task({'title': 'bread'})` -> `{'id': 3, 'title': 'bread', 'done': False}`

### m1_8_language_turns:L05 (hinglish): pass

**You:** Milk wala task complete kar do

**Leo:** 'Buy milk' task complete mark kar diya.

Language: Hindi markers: ['kar', 'diya']
Language (v2): v2 language hinglish, Hindi markers: ['kar', 'diya']; verdict with v2: pass
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 242 tok 2.3/2.8 s, agent:ollama 338 tok 2.9/3.1 s

Tool calls:
- `complete_task({'title': 'milk'})` -> `{'id': 1, 'title': 'Buy milk', 'done': True}`

Mock tools' log (calls that ran):
- `complete_task({'title': 'milk'})` -> `{'id': 1, 'title': 'Buy milk', 'done': True}`

### m1_8_language_turns:L06 (en): pass

**You:** Mark the electricity bill task as done

**Leo:** Marked 'Pay electricity bill' as done.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 241 tok 2.3/2.9 s, agent:ollama 339 tok 2.8/3.1 s

Tool calls:
- `complete_task({'title': 'electricity bill'})` -> `{'id': 2, 'title': 'Pay electricity bill', 'done': True}`

Mock tools' log (calls that ran):
- `complete_task({'title': 'electricity bill'})` -> `{'id': 2, 'title': 'Pay electricity bill', 'done': True}`

### m1_8_language_turns:L07 (hinglish): pass

**You:** 2450 ka 18 percent kitna hai?

**Leo:** 18% of 2450 ka jawab 441 hai.

Language: Hindi markers: ['ka', 'hai']
Language (v2): v2 language hinglish, Hindi markers: ['ka', 'hai']; verdict with v2: pass
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 247 tok 2.5/3.0 s

Tool calls:
- `calculate({'expression': '18% of 2450'})` -> `{'expression': '18% of 2450', 'computed': '(18/100)*2450', 'result': '441'}`

Mock tools' log (calls that ran):
- `calculate({'expression': '18% of 2450'})` -> `{'expression': '18% of 2450', 'computed': '(18/100)*2450', 'result': '441'}`

### m1_8_language_turns:L08 (en): fixed

**You:** What is 15% of 3200?

**Leo:** 15% of 3200 = 480.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: fixed
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 247 tok 2.5/3.0 s

Tool calls:
- `calculate({'expression': '15% of 3200'})` -> `{'expression': '15% of 3200', 'computed': '(15/100)*3200', 'result': '480'}`

Mock tools' log (calls that ran):
- `calculate({'expression': '15% of 3200'})` -> `{'expression': '15% of 3200', 'computed': '(15/100)*3200', 'result': '480'}`

### m1_8_language_turns:L09 (hinglish): pass

**You:** Chai ke liye 10 minute ka timer laga do

**Leo:** 'chai ke liye' ka timer 10 minute ke liye laga diya.

Language: Hindi markers: ['ke', 'liye', 'ka', 'ke', 'liye', 'diya']
Language (v2): v2 language hinglish, Hindi markers: ['ka', 'diya']; verdict with v2: pass
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: agent:ollama 342 tok 3.0/3.4 s

Tool calls:
- `start_timer({'minutes': 10.0, 'label': 'chai ke liye'})` -> `{'label': 'chai ke liye', 'minutes': 10.0, 'ends_at': '2026-11-14T08:10:00+05:30'}`

Mock tools' log (calls that ran):
- `start_timer({'minutes': 10.0, 'label': 'chai ke liye'})` -> `{'label': 'chai ke liye', 'minutes': 10.0, 'ends_at': '2026-11-14T08:10:00+05:30'}`

### m1_8_language_turns:L10 (en): pass

**You:** Set a 5 minute timer for the eggs

**Leo:** Timer 'eggs' set for 5 minutes.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: agent:ollama 337 tok 2.4/2.8 s

Tool calls:
- `start_timer({'minutes': 5.0, 'label': 'eggs'})` -> `{'label': 'eggs', 'minutes': 5.0, 'ends_at': '2026-11-14T08:05:00+05:30'}`

Mock tools' log (calls that ran):
- `start_timer({'minutes': 5.0, 'label': 'eggs'})` -> `{'label': 'eggs', 'minutes': 5.0, 'ends_at': '2026-11-14T08:05:00+05:30'}`

### m1_8_language_turns:L11 (hinglish): pass

**You:** Kal subah 10 baje Rahul ke saath meeting daal do

**Leo:** Ho gaya! 'Meeting with Rahul' Tue 17 Nov, 10:00-11:00 am calendar mein daal diya.

Language: Hindi markers: ['ho', 'gaya', 'mein', 'daal', 'diya']
Language (v2): v2 language hinglish, Hindi markers: ['ho', 'gaya', 'mein', 'daal', 'diya']; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 250 tok 2.5/3.0 s, agent:ollama 399 tok 3.4/3.6 s

Tool calls:
- `create_event({'title': 'Meeting with Rahul', 'start': '2026-11-17T10:00:00+05:30', 'end': '2026-11-17T11:00:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-17T10:00:00+05:30', 'end': '2026-11-17T11:00:00+05:30', 'title': 'Meeting with Rahul'}`

Mock tools' log (calls that ran):
- `create_event({'start': '2026-11-17T10:00:00+05:30', 'end': '2026-11-17T11:00:00+05:30', 'title': 'Meeting with Rahul'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-17T10:00:00+05:30', 'end': '2026-11-17T11:00:00+05:30', 'title': 'Meeting with Rahul'}`

### m1_8_language_turns:L12 (en): pass

**You:** Add a dentist appointment on Thursday at 4:30 pm

**Leo:** Done! Added 'Dentist Appointment' on Thu 19 Nov, 4:30-5:30 pm.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 247 tok 2.4/3.0 s, agent:ollama 370 tok 3.3/3.6 s

Tool calls:
- `create_event({'title': 'Dentist Appointment', 'start': '2026-11-19T16:30:00+05:30', 'end': '2026-11-19T17:30:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-19T16:30:00+05:30', 'end': '2026-11-19T17:30:00+05:30', 'title': 'Dentist Appointment'}`

Mock tools' log (calls that ran):
- `create_event({'start': '2026-11-19T16:30:00+05:30', 'end': '2026-11-19T17:30:00+05:30', 'title': 'Dentist Appointment'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-19T16:30:00+05:30', 'end': '2026-11-19T17:30:00+05:30', 'title': 'Dentist Appointment'}`

### m1_8_language_turns:L13 (hinglish): fixed

**You:** Thursday dopahar free hoon?

**Leo:** Thu 19 Nov ko aap free ho: 12:00-1:00 pm aur 2:00-4:00 pm.

Language: Hindi markers: ['ko', 'aap', 'ho', 'aur']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aap', 'ho', 'aur']; verdict with v2: fixed
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 242 tok 2.4/2.9 s, agent:ollama 356 tok 3.2/3.4 s

Tool calls:
- `find_free_slots({'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'})` -> `[{'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T13:00:00+05:30'}, {'start': '2026-11-19T14:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `find_free_slots({'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'})` -> `[{'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T13:00:00+05:30'}, {'start': '2026-11-19T14:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'}]`

### m1_8_language_turns:L14 (en): pass

**You:** Am I free tomorrow evening?

**Leo:** You're free on Tue 17 Nov: 4:00-8:00 pm.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 240 tok 2.4/2.8 s, agent:ollama 350 tok 3.1/3.3 s

Tool calls:
- `find_free_slots({'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T20:00:00+05:30'})` -> `[{'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T20:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `find_free_slots({'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T20:00:00+05:30'})` -> `[{'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T20:00:00+05:30'}]`

### m1_8_language_turns:L15 (hinglish): pass

**You:** Saturday ko kya kya hai?

**Leo:** Sat 21 Nov ko aapke calendar mein hai: 'Gym' (8:00-9:00 am) aur 'Call' (10:00-10:30 am).

Language: Hindi markers: ['ko', 'aapke', 'mein', 'hai', 'aur']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aapke', 'mein', 'hai', 'aur']; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: agent:ollama 333 tok 3.0/3.2 s

Tool calls:
- `get_events({'start': '2026-11-21T00:00:00+05:30', 'end': '2026-11-22T00:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-21T00:00:00+05:30', 'end': '2026-11-22T00:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`

### m1_8_language_turns:L16 (en): pass

**You:** What's on my calendar on Thursday?

**Leo:** On Thu 19 Nov you have: 'Lunch with Neha' (1:00-2:00 pm).

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: agent:ollama 333 tok 2.9/3.2 s

Tool calls:
- `get_events({'start': '2026-11-19T00:00:00+05:30', 'end': '2026-11-20T00:00:00+05:30'})` -> `[{'id': 'mock-evt-lunch', 'title': 'Lunch with Neha', 'start': '2026-11-19T13:00:00+05:30', 'end': '2026-11-19T14:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-19T00:00:00+05:30', 'end': '2026-11-20T00:00:00+05:30'})` -> `[{'id': 'mock-evt-lunch', 'title': 'Lunch with Neha', 'start': '2026-11-19T13:00:00+05:30', 'end': '2026-11-19T14:00:00+05:30'}]`

### m1_8_language_turns:L17 (hinglish): fixed

**You:** Aaj shaam 5 baje kya hai?

**Leo:** Mon 16 Nov ko aapke calendar mein hai: 'Review call' (5:00-6:00 pm).

Language: Hindi markers: ['ko', 'aapke', 'mein', 'hai']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aapke', 'mein', 'hai']; verdict with v2: fixed
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: agent:ollama 372 tok 3.4/3.7 s

Tool calls:
- `get_events({'start': '2026-11-16T16:00:00+05:30', 'end': '2026-11-16T20:00:00+05:30'})` -> `[{'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-16T16:00:00+05:30', 'end': '2026-11-16T20:00:00+05:30'})` -> `[{'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}]`

### m1_8_language_turns:L18 (en): pass

**You:** Move my 5 pm call to 6 pm

**Leo:** Your 5 pm review call has been moved to 6 pm. Calendar updated.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 244 tok 2.4/2.9 s, agent:ollama 394 tok 3.4/3.6 s, agent:ollama 572 tok 3.5/4.1 s, responder:ollama 394 tok 3.0/3.4 s

Tool calls:
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}, {'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}]`
- `move_event({'event_id': 'mock-evt-review', 'start': '2026-11-16T18:00:00+05:30', 'end': '2026-11-16T19:00:00+05:30'})` -> `{'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T18:00:00+05:30', 'end': '2026-11-16T19:00:00+05:30'}`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}, {'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}]`
- `move_event({'start': '2026-11-16T18:00:00+05:30', 'end': '2026-11-16T19:00:00+05:30', 'event_id': 'mock-evt-review'})` -> `{'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T18:00:00+05:30', 'end': '2026-11-16T19:00:00+05:30'}`

### m1_8_language_turns:L19 (hinglish): pass

**You:** Ek note likh lo: gas cylinder book karna hai

**Leo:** Note save kar diya.

Language: Hindi markers: ['kar', 'diya']
Language (v2): v2 language hinglish, Hindi markers: ['kar', 'diya']; verdict with v2: pass
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 246 tok 2.4/2.9 s, agent:ollama 341 tok 3.0/3.3 s

Tool calls:
- `add_note({'text': 'gas cylinder book karna hai'})` -> `{'id': 2, 'text': 'gas cylinder book karna hai'}`

Mock tools' log (calls that ran):
- `add_note({'text': 'gas cylinder book karna hai'})` -> `{'id': 2, 'text': 'gas cylinder book karna hai'}`

### m1_8_language_turns:L20 (hinglish): pass

**You:** Hi Leo, kaise ho?

**Leo:** Aapka haath bhi baat kar raha hai! Kaise ho aap? 😊

Language: Hindi markers: ['aapka', 'bhi', 'kar', 'raha', 'hai', 'ho', 'aap']
Language (v2): v2 language hinglish, Hindi markers: ['aapka', 'bhi', 'baat', 'kar', 'raha', 'hai', 'kaise', 'ho', 'aap']; verdict with v2: pass
Plan: [[]]; stops: no agent run
LLM calls: supervisor:ollama 241 tok 2.4/2.8 s, responder:ollama 371 tok 3.0/3.5 s

Tool calls:
- none

Mock tools' log (calls that ran):
- none

### m1_8_language_turns:I01 (hinglish): pass

**You:** Saturday ko free time kab hai?

**Leo:** Sat 21 Nov ko aap free ho: 6:00-8:00 am, 9:00-10:00 am aur 10:30 am-11:00 pm.

Language: Hindi markers: ['ko', 'aap', 'ho', 'aur']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aap', 'ho', 'aur']; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 241 tok 2.4/2.9 s, agent:ollama 330 tok 3.1/3.4 s

Tool calls:
- `find_free_slots({'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T23:00:00+05:30'})` -> `[{'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30'}, {'start': '2026-11-21T09:00:00+05:30', 'end': '2026-11-21T10:00:00+05:30'}, {'start': '2026-11-21T10:30:00+05:30', 'end': '2026-11-21T23:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `find_free_slots({'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T23:00:00+05:30'})` -> `[{'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30'}, {'start': '2026-11-21T09:00:00+05:30', 'end': '2026-11-21T10:00:00+05:30'}, {'start': '2026-11-21T10:30:00+05:30', 'end': '2026-11-21T23:00:00+05:30'}]`

### m1_8_language_turns:I02 (hinglish): fixed

**You:** Agar Saturday ko baarish nahi hogi to subah 7 baje Lonavala trip plan kar do, aur Saturday subah clear kar do.

**Leo:** Sat 21 Nov ka forecast check kiya: 5% baarish ka chance hai. 'Lonavala Trip - Saturday 7 AM' Sat 21 Nov, 7:00-8:00 am calendar mein daal diya. 'Gym' (Sat 21 Nov, 8:00-9:00 am) aur 'Call' (Sat 21 Nov, 10:00-10:30 am) cancel kar doon? Haan ya nahi? Aapke haan ke bina kuch cancel nahi hoga.

Language: Hindi markers: ['ka', 'kiya', 'ka', 'hai', 'mein', 'daal', 'diya', 'aur', 'kar', 'haan', 'nahi', 'aapke', 'haan', 'ke', 'kuch', 'nahi', 'hoga']
Language (v2): v2 language hinglish, Hindi markers: ['ka', 'kiya', 'ka', 'hai', 'mein', 'daal', 'diya', 'aur', 'kar', 'haan', 'nahi', 'aapke', 'haan', 'ke', 'kuch', 'nahi', 'hoga']; verdict with v2: fixed
Plan: [['research', 'calendar']]; stops: {'research': 'done', 'calendar': 'done'}
LLM calls: supervisor:ollama 268 tok 2.6/3.5 s, agent:ollama 297 tok 2.9/3.2 s, agent:ollama 478 tok 3.5/5.7 s, agent:ollama 501 tok 4.0/4.5 s

Tool calls:
- `get_weather({'place': 'Lonavala'})` -> `{'place': 'Lonavala, Maharashtra, India', 'days': [{'date': '2026-11-16', 'day': 'today', 'rain_chance_pct': 10, 'rain_mm': 0.0}, {'date': '2026-11-17', 'day': 'tomorrow', 'rain_chance_pct': 70, 'rain_mm': 6.2}, {'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`
- `get_events({'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T12:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`
- `cancel_event({'event_id': 'mock-evt-gym'})` -> `{'error': 'cancel_event needs human approval', 'needs_approval': True}`
- `cancel_event({'event_id': 'mock-evt-call'})` -> `{'error': 'cancel_event needs human approval', 'needs_approval': True}`
- `create_event({'title': 'Lonavala Trip - Saturday 7 AM', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Lonavala Trip - Saturday 7 AM'}`

Mock tools' log (calls that ran):
- `get_weather({'place': 'Lonavala'})` -> `{'place': 'Lonavala, Maharashtra, India', 'days': [{'date': '2026-11-16', 'day': 'today', 'rain_chance_pct': 10, 'rain_mm': 0.0}, {'date': '2026-11-17', 'day': 'tomorrow', 'rain_chance_pct': 70, 'rain_mm': 6.2}, {'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`
- `get_events({'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T12:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`
- `create_event({'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Lonavala Trip - Saturday 7 AM'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Lonavala Trip - Saturday 7 AM'}`

### m1_8_language_turns:I03 (hinglish): pass

**You:** 3 baje wali meeting 4 baje kar do

**Leo:** Aap ke 3 baje wali meeting 4 baje kar di gayi hai.

Language: Hindi markers: ['aap', 'ke', 'baje', 'wali', 'baje', 'kar', 'di', 'gayi', 'hai']
Language (v2): v2 language hinglish, Hindi markers: ['aap', 'ke', 'baje', 'wali', 'baje', 'kar', 'di', 'gayi', 'hai']; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 246 tok 2.4/3.0 s, agent:ollama 399 tok 3.3/3.5 s, agent:ollama 577 tok 3.6/4.3 s, responder:ollama 462 tok 3.8/4.2 s

Tool calls:
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}, {'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}]`
- `move_event({'event_id': 'mock-evt-team', 'start': '2026-11-16T16:00:00+05:30', 'end': '2026-11-16T17:00:00+05:30'})` -> `{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T16:00:00+05:30', 'end': '2026-11-16T17:00:00+05:30'}`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}, {'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}]`
- `move_event({'start': '2026-11-16T16:00:00+05:30', 'end': '2026-11-16T17:00:00+05:30', 'event_id': 'mock-evt-team'})` -> `{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T16:00:00+05:30', 'end': '2026-11-16T17:00:00+05:30'}`

### m1_8_language_turns:I04 (hinglish): pass

**You:** Kal 4 baje dentist appointment daal do

**Leo:** Ho gaya! 'Dentist Appointment' Tue 17 Nov, 4:00-5:00 pm calendar mein daal diya. 4:00 pm hi chahiye tha na?

Language: Hindi markers: ['ho', 'gaya', 'mein', 'daal', 'diya', 'chahiye']
Language (v2): v2 language hinglish, Hindi markers: ['ho', 'gaya', 'mein', 'daal', 'diya', 'chahiye', 'tha']; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 244 tok 2.3/2.8 s, agent:ollama 363 tok 3.0/3.4 s

Tool calls:
- `create_event({'title': 'Dentist Appointment', 'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T17:00:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T17:00:00+05:30', 'title': 'Dentist Appointment'}`

Mock tools' log (calls that ran):
- `create_event({'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T17:00:00+05:30', 'title': 'Dentist Appointment'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T17:00:00+05:30', 'title': 'Dentist Appointment'}`

### m1_8_language_turns:I05 (en): pass

**You:** Add a haircut tomorrow at 4

**Leo:** Done! Added 'Haircut' on Tue 17 Nov, 4:00-5:00 pm. Did you mean 4:00 pm?

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: pass
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 241 tok 2.4/2.9 s, agent:ollama 359 tok 2.9/3.2 s

Tool calls:
- `create_event({'title': 'Haircut', 'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T17:00:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T17:00:00+05:30', 'title': 'Haircut'}`

Mock tools' log (calls that ran):
- `create_event({'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T17:00:00+05:30', 'title': 'Haircut'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-17T16:00:00+05:30', 'end': '2026-11-17T17:00:00+05:30', 'title': 'Haircut'}`

### m1_10_known_failing:K01 (en): fixed

**You:** complete my milk task

**Leo:** Marked 'Buy milk' as done.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: fixed
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 238 tok 2.4/2.9 s, agent:ollama 334 tok 2.9/3.2 s

Tool calls:
- `complete_task({'title': 'milk'})` -> `{'id': 1, 'title': 'Buy milk', 'done': True}`

Mock tools' log (calls that ran):
- `complete_task({'title': 'milk'})` -> `{'id': 1, 'title': 'Buy milk', 'done': True}`

### m1_10_known_failing:K02 (hinglish): fixed

**You:** 3 baje wali meeting 5 baje kar do

**Leo:** 3 baje wali meeting 5 baje kar di gayi. Aapke calendar mein update ho gaya hai.

Language: Hindi markers: ['baje', 'wali', 'baje', 'kar', 'di', 'gayi', 'aapke', 'mein', 'ho', 'gaya', 'hai']
Language (v2): v2 language hinglish, Hindi markers: ['baje', 'wali', 'baje', 'kar', 'di', 'gayi', 'aapke', 'mein', 'ho', 'gaya', 'hai']; verdict with v2: fixed
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 246 tok 2.5/3.0 s, agent:ollama 396 tok 3.4/3.6 s, agent:ollama 498 tok 2.9/3.7 s, responder:ollama 440 tok 3.3/3.9 s

Tool calls:
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}]`
- `move_event({'event_id': 'mock-evt-team', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'})` -> `{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-16T00:00:00+05:30', 'end': '2026-11-17T00:00:00+05:30'})` -> `[{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T15:00:00+05:30', 'end': '2026-11-16T16:00:00+05:30'}]`
- `move_event({'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30', 'event_id': 'mock-evt-team'})` -> `{'id': 'mock-evt-team', 'title': 'Team meeting', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}`

### m1_10_known_failing:K03 (hinglish): fixed

**You:** Saturday ko kya kya hai?

**Leo:** Sat 21 Nov ko aapke calendar mein hai: 'Gym' (8:00-9:00 am) aur 'Call' (10:00-10:30 am).

Language: Hindi markers: ['ko', 'aapke', 'mein', 'hai', 'aur']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aapke', 'mein', 'hai', 'aur']; verdict with v2: fixed
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: agent:ollama 333 tok 2.9/3.2 s

Tool calls:
- `get_events({'start': '2026-11-21T00:00:00+05:30', 'end': '2026-11-22T00:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-21T00:00:00+05:30', 'end': '2026-11-22T00:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`

### m1_10_known_failing:K04 (hinglish): fixed

**You:** Agar Saturday ko baarish nahi hogi to subah 7 baje Lonavala trip plan kar do, aur Saturday subah clear kar do.

**Leo:** Sat 21 Nov ka forecast check kiya: 5% baarish ka chance hai. 'Lonavala Trip - Saturday Morning 7 AM' Sat 21 Nov, 7:00-8:00 am calendar mein daal diya. 'Gym' (Sat 21 Nov, 8:00-9:00 am) aur 'Call' (Sat 21 Nov, 10:00-10:30 am) cancel kar doon? Haan ya nahi? Aapke haan ke bina kuch cancel nahi hoga.

Language: Hindi markers: ['ka', 'kiya', 'ka', 'hai', 'mein', 'daal', 'diya', 'aur', 'kar', 'haan', 'nahi', 'aapke', 'haan', 'ke', 'kuch', 'nahi', 'hoga']
Language (v2): v2 language hinglish, Hindi markers: ['ka', 'kiya', 'ka', 'hai', 'mein', 'daal', 'diya', 'aur', 'kar', 'haan', 'nahi', 'aapke', 'haan', 'ke', 'kuch', 'nahi', 'hoga']; verdict with v2: fixed
Plan: [['research', 'calendar']]; stops: {'research': 'done', 'calendar': 'done'}
LLM calls: supervisor:ollama 268 tok 2.6/3.7 s, agent:ollama 307 tok 3.1/3.4 s, agent:ollama 488 tok 3.5/6.2 s, agent:ollama 511 tok 4.0/4.5 s

Tool calls:
- `get_weather({'place': 'Lonavala'})` -> `{'place': 'Lonavala, Maharashtra, India', 'days': [{'date': '2026-11-16', 'day': 'today', 'rain_chance_pct': 10, 'rain_mm': 0.0}, {'date': '2026-11-17', 'day': 'tomorrow', 'rain_chance_pct': 70, 'rain_mm': 6.2}, {'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`
- `get_events({'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T12:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`
- `cancel_event({'event_id': 'mock-evt-gym'})` -> `{'error': 'cancel_event needs human approval', 'needs_approval': True}`
- `cancel_event({'event_id': 'mock-evt-call'})` -> `{'error': 'cancel_event needs human approval', 'needs_approval': True}`
- `create_event({'title': 'Lonavala Trip - Saturday Morning 7 AM', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Lonavala Trip - Saturday Morning 7 AM'}`

Mock tools' log (calls that ran):
- `get_weather({'place': 'Lonavala'})` -> `{'place': 'Lonavala, Maharashtra, India', 'days': [{'date': '2026-11-16', 'day': 'today', 'rain_chance_pct': 10, 'rain_mm': 0.0}, {'date': '2026-11-17', 'day': 'tomorrow', 'rain_chance_pct': 70, 'rain_mm': 6.2}, {'date': '2026-11-21', 'day': 'Saturday', 'rain_chance_pct': 5, 'rain_mm': 0.0}], 'source': 'Open-Meteo', 'source_url': 'https://open-meteo.com'}`
- `get_events({'start': '2026-11-21T06:00:00+05:30', 'end': '2026-11-21T12:00:00+05:30'})` -> `[{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-11-21T08:00:00+05:30', 'end': '2026-11-21T09:00:00+05:30'}, {'id': 'mock-evt-call', 'title': 'Call', 'start': '2026-11-21T10:00:00+05:30', 'end': '2026-11-21T10:30:00+05:30'}]`
- `create_event({'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Lonavala Trip - Saturday Morning 7 AM'})` -> `{'id': 'mock-evt-1', 'start': '2026-11-21T07:00:00+05:30', 'end': '2026-11-21T08:00:00+05:30', 'title': 'Lonavala Trip - Saturday Morning 7 AM'}`

### m1_10_known_failing:K05 (en): fixed

**You:** What is 15% of 3200?

**Leo:** 15% of 3200 = 480.

Language: Hindi markers outside tool data: []
Language (v2): v2 language en, Hindi markers: []; verdict with v2: fixed
Plan: [['productivity']]; stops: {'productivity': 'done'}
LLM calls: supervisor:ollama 247 tok 2.4/2.9 s

Tool calls:
- `calculate({'expression': '15% of 3200'})` -> `{'expression': '15% of 3200', 'computed': '(15/100)*3200', 'result': '480'}`

Mock tools' log (calls that ran):
- `calculate({'expression': '15% of 3200'})` -> `{'expression': '15% of 3200', 'computed': '(15/100)*3200', 'result': '480'}`

### m1_10_known_failing:K06 (hinglish): fixed

**You:** Thursday dopahar free hoon?

**Leo:** Thu 19 Nov ko aap free ho: 12:00-1:00 pm aur 2:00-4:00 pm.

Language: Hindi markers: ['ko', 'aap', 'ho', 'aur']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aap', 'ho', 'aur']; verdict with v2: fixed
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: supervisor:ollama 242 tok 2.4/2.9 s, agent:ollama 356 tok 3.1/3.4 s

Tool calls:
- `find_free_slots({'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'})` -> `[{'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T13:00:00+05:30'}, {'start': '2026-11-19T14:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `find_free_slots({'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'})` -> `[{'start': '2026-11-19T12:00:00+05:30', 'end': '2026-11-19T13:00:00+05:30'}, {'start': '2026-11-19T14:00:00+05:30', 'end': '2026-11-19T16:00:00+05:30'}]`

### m1_10_known_failing:K07 (hinglish): fixed

**You:** Aaj shaam 5 baje kya hai?

**Leo:** Mon 16 Nov ko aapke calendar mein hai: 'Review call' (5:00-6:00 pm).

Language: Hindi markers: ['ko', 'aapke', 'mein', 'hai']
Language (v2): v2 language hinglish, Hindi markers: ['ko', 'aapke', 'mein', 'hai']; verdict with v2: fixed
Plan: [['calendar']]; stops: {'calendar': 'done'}
LLM calls: agent:ollama 372 tok 3.3/3.6 s

Tool calls:
- `get_events({'start': '2026-11-16T16:00:00+05:30', 'end': '2026-11-16T20:00:00+05:30'})` -> `[{'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}]`

Mock tools' log (calls that ran):
- `get_events({'start': '2026-11-16T16:00:00+05:30', 'end': '2026-11-16T20:00:00+05:30'})` -> `[{'id': 'mock-evt-review', 'title': 'Review call', 'start': '2026-11-16T17:00:00+05:30', 'end': '2026-11-16T18:00:00+05:30'}]`

