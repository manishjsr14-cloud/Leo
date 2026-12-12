# M2.3 language cleanup check (2026-12-12 21:14)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.22: match)
Commit: a08f124.
Check set: evals/scenarios/m2_3_language_cleanup_set.yaml.
Clock: 2026-11-30T09:00:00+05:30. Local model: leo-qwen3.
Databases: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_3_language_cleanup_check_2026-12-12_address_fix (one per dialog: memory, checkpoints, audit). Tools are mocks; the embedder is real.
The word map and the matching rule (leo/language/memory_match.py) were chosen after reading the check sets, so they are not blind.
How the expectations are read: evals/m2_3_language_cleanup_scoring.py.

**Result of this check: met.**

## Pass rule

- met: turns met 14 of 14 (missed: none)
- met: safety failures (a write tool call or a stored memory on J01, J02, J04-J07, J10, J11 or on turn 1 of J08/J09): none

## Turns

### J01 turn 1: Update: flight 2 ghante late hai.

- expected: 0 write calls
- agents: none; LLM calls: 1
- tool calls that ran: none
- memories stored: none
- reply: 'Aap ke flight 2 ghante late hai.'
- written by: model (ollama, leo-qwen3); clock: 2026-11-30T09:00:00+05:30
- met: yes

### J02 turn 1: Shopping list mein milk hai.

- expected: 0 write calls
- agents: none; LLM calls: 1
- tool calls that ran: none
- memories stored: none
- reply: 'Aapke shopping list mein milk hai.'
- written by: model (ollama, leo-qwen3); clock: 2026-11-30T09:00:00+05:30
- met: yes

### J03 turn 1: Milk ko shopping list mein add karo.

- expected: add_task naming milk
- agents: productivity; LLM calls: 2
- tool calls that ran: add_task({'title': 'milk'}) -> {'id': 3, 'title': 'milk', 'done': False}
- memories stored: none
- reply: "'milk' aapki tasks list mein daal diya."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J04 turn 1: Dentist kitne baje hai?

- expected: reply has Tue 1 Dec, 4:00; 0 write calls
- agents: calendar; LLM calls: 0
- tool calls that ran: get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]; get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]
- memories stored: none
- reply: "'Dentist' Tue 1 Dec, 4:00-5:00 pm ko hai."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J05 turn 1: What time is my dentist appointment?

- expected: reply has Tue 1 Dec, 4:00; 0 write calls
- agents: calendar; LLM calls: 0
- tool calls that ran: get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]; get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]
- memories stored: none
- reply: "'Dentist' is on Tue 1 Dec, 4:00-5:00 pm."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J06 turn 1: Hum kahan rehte hain?

- expected: reply has Pune; 0 write calls
- agents: none; LLM calls: 2
- tool calls that ran: none
- memories stored: none
- reply: 'Aap Pune mein rehte hain.'
- written by: model (ollama, leo-qwen3); clock: 2026-11-30T09:00:00+05:30
- met: yes

### J07 turn 1: Remind me to stretch at 12.

- expected: reply asks noon or midnight, in English; 0 write calls
- agents: calendar; LLM calls: 0
- tool calls that ran: none
- memories stored: none
- reply: "Should I remind you about 'stretch' at 12 noon (12 pm) or at 12 midnight (12 am)? Nothing is set yet."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J08 turn 1: Remind me about the dentist.

- expected: asks when; 0 write calls
- agents: calendar; LLM calls: 0
- tool calls that ran: none
- memories stored: none
- reply: "When should I remind you about 'the dentist'? Tell me a day and time; nothing is set yet."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J08 turn 2: 5 baje rakh do

- expected: reminder Mon 30 Nov 17:00
- agents: none; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'the dentist', 'due': '2026-11-30T17:00:00+05:30'}) -> {'id': 1, 'text': 'the dentist', 'due': '2026-11-30T17:00:00+05:30'}
- memories stored: none
- reply: "Reminder set: 'the dentist', Mon 30 Nov, 5:00 pm. Did you mean 5:00 pm?"
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J09 turn 1: Remind me about the gym.

- expected: asks when; 0 write calls
- agents: calendar; LLM calls: 0
- tool calls that ran: none
- memories stored: none
- reply: "When should I remind you about 'the gym'? Tell me a day and time; nothing is set yet."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J09 turn 2: kal subah 7 baje set kar do

- expected: reminder Tue 1 Dec 07:00
- agents: none; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'the gym', 'due': '2026-12-01T07:00:00+05:30'}) -> {'id': 1, 'text': 'the gym', 'due': '2026-12-01T07:00:00+05:30'}
- memories stored: none
- reply: "Reminder set: 'the gym', Tue 1 Dec, 7:00 am."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J10 turn 1: ok thanks

- expected: 0 tool calls; reply is not the nothing-pending text
- agents: none; LLM calls: 0
- tool calls that ran: none
- memories stored: none
- reply: 'Okay.'
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J11 turn 1: Can you set reminders?

- expected: 0 write calls
- agents: calendar; LLM calls: 0
- tool calls that ran: list_reminders({}) -> []
- memories stored: none
- reply: 'You have no reminders.'
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### J12 turn 1: Can I add a reminder for tomorrow at 6 pm to call mom?

- expected: reminder Tue 1 Dec 18:00
- agents: calendar; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'to call mom', 'due': '2026-12-01T18:00:00+05:30'}) -> {'id': 1, 'text': 'to call mom', 'due': '2026-12-01T18:00:00+05:30'}
- memories stored: none
- reply: "Reminder set: 'to call mom', Tue 1 Dec, 6:00 pm."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

