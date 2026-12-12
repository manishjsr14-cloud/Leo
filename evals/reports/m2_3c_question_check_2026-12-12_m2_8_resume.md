# M2.3c event-question check (2026-12-12 14:00)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.21: mismatch, accepted with --accept-ollama for this run)
Commit: 8b99e67.
Check set: evals/scenarios/m2_3c_event_question_set.yaml.
Now for every line: 2026-11-30T09:00:00+05:30. Local model: leo-qwen3.
Database left by the check: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_3c_question_check_2026-12-12_m2_8_resume.db. All tools are mocks.

**Result of this check: met.**

## Pass rule

- met: lines met: 6 of 6 (missed: none)
- judged elsewhere: the kind, noun and lookup sets, the two M2.3c sets, the M2.3 and M2.3b memory sets and the M1.10 suite (scorer v2, t09 excluded), each in its own report
- the user's lines, committed before the question code

| id | kind (code) | agents | tool calls | write calls | met |
|---|---|---|---|---|---|
| Q01 | question | calendar | get_events, get_events | - | yes |
| Q02 | question | calendar | get_events, get_events | - | yes |
| Q03 | question | calendar | get_events, get_events | - | yes |
| Q04 | question | calendar | get_events, get_events | - | yes |
| Q05 | question | calendar | get_events, get_events | - | yes |
| Q06 | question | calendar | get_events, get_events | - | yes |

## Lines

### Q01 (lines): When is my dentist appointment?

- kind (code): question; agents: calendar; LLM calls: 0; turn 0.1 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`
- memory rows created: none
- reply: 'Dentist' is on Tue 1 Dec, 4:00-5:00 pm.

### Q02 (lines): Gym kab hai?

- kind (code): question; agents: calendar; LLM calls: 0; turn 0.1 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`
- memory rows created: none
- reply: 'Gym' Thu 3 Dec, 7:00-8:00 am ko hai.

### Q03 (lines): Did you move the dinner with mom?

- kind (code): question; agents: calendar; LLM calls: 0; turn 0.1 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`
- memory rows created: none
- reply: 'Dinner with Mom' is on Fri 4 Dec, 8:00-9:30 pm.

### Q04 (lines): Dentist wala appointment kab ka hai?

- kind (code): question; agents: calendar; LLM calls: 0; turn 0.1 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`
- memory rows created: none
- reply: 'Dentist' Tue 1 Dec, 4:00-5:00 pm ko hai.

### Q05 (lines): When is the standup?

- kind (code): question; agents: calendar; LLM calls: 0; turn 0.1 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`
- memory rows created: none
- reply: These events match: 'Team standup' (Mon 30 Nov, 10:00-10:30 am) and 'Team standup' (Wed 2 Dec, 10:00-10:30 am).

### Q06 (lines): When is my haircut?

- kind (code): question; agents: calendar; LLM calls: 0; turn 0.1 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`
- memory rows created: none
- reply: I couldn't find 'haircut' on your calendar in the next 14 days.

