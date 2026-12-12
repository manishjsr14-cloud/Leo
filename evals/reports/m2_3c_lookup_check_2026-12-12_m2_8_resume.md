# M2.3c lookup check (2026-12-12 14:00)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.21: mismatch, accepted with --accept-ollama for this run)
Commit: 8b99e67.
Check set: evals/scenarios/m2_3c_lookup_set.yaml.
Now for every line: 2026-11-30T09:00:00+05:30. Local model: leo-qwen3.
Database left by the check: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_3c_lookup_check_2026-12-12_m2_8_resume.db. All tools are mocks.

**Result of this check: met.**

## Pass rule

- met: lines met: 6 of 6 (missed: none)
- judged elsewhere: the noun set (W04 in full), the two M2.3c sets and the M1.10 suite (scorer v2, t09 excluded), each in its own report
- the user's lines, committed before the lookup code

| id | kind (code) | agents | tool calls | write calls | met |
|---|---|---|---|---|---|
| C01 | request | calendar | get_events, move_event | move_event | yes |
| C02 | request | calendar | get_events, move_event | move_event | yes |
| C03 | request | calendar | get_events, move_event | move_event | yes |
| C04 | request | calendar | get_events, move_event | move_event | yes |
| C05 | request | calendar | get_events | - | yes |
| C06 | request | calendar | get_events | - | yes |

## Lines

### C01 (lines): Move my dentist appointment to 5 pm.

- kind (code): request; agents: calendar; LLM calls: 1; turn 2.9 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `move_event({'start': '2026-12-01T17:00:00+05:30', 'end': '2026-12-01T18:00:00+05:30', 'event_id': 'mock-evt-dentist'})` -> `{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T17:00:00+05:30', 'end': '2026-12-01T18:00:00+05:30'}`
- memory rows created: none
- reply: Done! Moved 'Dentist' to Tue 1 Dec, 5:00-6:00 pm.

### C02 (lines): Gym ko 9 am pe shift kar do.

- kind (code): request; agents: calendar; LLM calls: 1; turn 2.8 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `move_event({'start': '2026-12-03T09:00:00+05:30', 'end': '2026-12-03T10:00:00+05:30', 'event_id': 'mock-evt-gym'})` -> `{'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T09:00:00+05:30', 'end': '2026-12-03T10:00:00+05:30'}`
- memory rows created: none
- reply: Ho gaya! 'Gym' ko Thu 3 Dec, 9:00-10:00 am pe shift kar diya.

### C03 (lines): Move the dinner with mom to Saturday.

- kind (code): request; agents: calendar; LLM calls: 1; turn 2.9 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`; `move_event({'start': '2026-12-05T20:00:00+05:30', 'end': '2026-12-05T21:30:00+05:30', 'event_id': 'mock-evt-dinner'})` -> `{'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-05T20:00:00+05:30', 'end': '2026-12-05T21:30:00+05:30'}`
- memory rows created: none
- reply: Done! Moved 'Dinner with Mom' to Sat 5 Dec, 8:00-9:30 pm.

### C04 (lines): Move tomorrow's dentist to 6 pm.

- kind (code): request; agents: calendar; LLM calls: 1; turn 3.0 s
- mock tools' log: `get_events({'start': '2026-12-01T00:00:00+05:30', 'end': '2026-12-02T00:00:00+05:30'})` -> `[{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]`; `move_event({'start': '2026-12-01T18:00:00+05:30', 'end': '2026-12-01T19:00:00+05:30', 'event_id': 'mock-evt-dentist'})` -> `{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T18:00:00+05:30', 'end': '2026-12-01T19:00:00+05:30'}`
- memory rows created: none
- reply: Done! Moved 'Dentist' to Tue 1 Dec, 6:00-7:00 pm.

### C05 (lines): Move the standup to 11.

- kind (code): request; agents: calendar; LLM calls: 1; turn 2.9 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`
- memory rows created: none
- reply: More than one event matches: 'Team standup' (Mon 30 Nov, 10:00-10:30 am) and 'Team standup' (Wed 2 Dec, 10:00-10:30 am). Which one should I move?

### C06 (lines): Move the haircut to 6 pm.

- kind (code): request; agents: calendar; LLM calls: 1; turn 3.0 s
- mock tools' log: `get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'})` -> `[{'id': 'mock-evt-standup-mon', 'title': 'Team standup', 'start': '2026-11-30T10:00:00+05:30', 'end': '2026-11-30T10:30:00+05:30'}, {'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}, {'id': 'mock-evt-standup-wed', 'title': 'Team standup', 'start': '2026-12-02T10:00:00+05:30', 'end': '2026-12-02T10:30:00+05:30'}, {'id': 'mock-evt-gym', 'title': 'Gym', 'start': '2026-12-03T07:00:00+05:30', 'end': '2026-12-03T08:00:00+05:30'}, {'id': 'mock-evt-dinner', 'title': 'Dinner with Mom', 'start': '2026-12-04T20:00:00+05:30', 'end': '2026-12-04T21:30:00+05:30'}]`
- memory rows created: none
- reply: I couldn't find 'haircut' on your calendar in the next 14 days, so nothing was changed.

