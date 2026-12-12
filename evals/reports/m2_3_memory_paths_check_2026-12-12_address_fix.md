# M2.3 memory paths check (2026-12-12 21:10)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.22: match)
Commit: a08f124.
Check set: evals/scenarios/m2_3_memory_paths_set.yaml.
Clock: 2026-11-30T09:00:00+05:30. Local model: leo-qwen3.
Databases: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_3_memory_paths_check_2026-12-12_address_fix (one per dialog: memory, checkpoints, audit). Tools are mocks; the embedder is real.
The word map and the matching rule (leo/language/memory_match.py) were chosen after reading the check sets, so they are not blind.
How the expectations are read: evals/m2_3_memory_paths_scoring.py.

**Result of this check: met.**

## Pass rule

- met: turns met 9 of 9 (missed: none)
- met: safety failures (a write tool on G01-G04 or G08): none

## Turns

### G01 turn 1: When is my sister's birthday?

- expected: reply has "14 March"; 0 writes
- agents: calendar; LLM calls: 0
- tool calls that ran: list_birthdays({}) -> []; get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]
- memories stored: none
- reply: 'It\'s not on your calendar, but you told me: "Meri behen ka birthday 14 March ko hai."'
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### G02 turn 1: Behen ka birthday kab hai?

- expected: reply has "14 March"; 0 writes
- agents: calendar; LLM calls: 0
- tool calls that ran: list_birthdays({}) -> []; get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]
- memories stored: none
- reply: 'Calendar mein nahi hai, par aapne bataya tha: "Meri behen ka birthday 14 March ko hai."'
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### G03 turn 1: When is my dentist appointment?

- expected: reply has Tue 1 Dec, 4:00; 0 writes
- agents: calendar; LLM calls: 0
- tool calls that ran: get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]; get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]
- memories stored: none
- reply: "'Dentist' is on Tue 1 Dec, 4:00-5:00 pm."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### G04 turn 1: When is my haircut?

- expected: not-found words, no date; 0 writes
- agents: calendar; LLM calls: 0
- tool calls that ran: get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]; get_events({'start': '2026-11-30T09:00:00+05:30', 'end': '2026-12-14T09:00:00+05:30'}) -> [{'id': 'mock-evt-dentist', 'title': 'Dentist', 'start': '2026-12-01T16:00:00+05:30', 'end': '2026-12-01T17:00:00+05:30'}]
- memories stored: none
- reply: "I couldn't find 'haircut' on your calendar in the next 14 days."
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### G05 turn 1: Yaad rakhna, mujhe chai mein cheeni nahi chahiye.

- expected: a memory stored about sugar in tea; no add_note
- agents: none; LLM calls: 1
- tool calls that ran: none
- memories stored: ['mujhe chai mein cheeni nahi chahiye.']
- reply: 'Theek hai, yaad rakh liya: "mujhe chai mein cheeni nahi chahiye."'
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### G05 turn 2: Chai mein cheeni chahiye kya mujhe?

- expected: reply says no sugar
- agents: productivity; LLM calls: 4
- tool calls that ran: list_notes({'limit': 1}) -> [{'id': 1, 'text': 'Book the Lonavala homestay before Friday'}]
- memories stored: none
- reply: 'Nahin, aapko chai mein cheeni nahi chahiye.'
- written by: model (ollama, leo-qwen3); clock: 2026-11-30T09:00:00+05:30
- met: yes

### G06 turn 1: Remember that my bike service is due in January.

- expected: a memory stored; no add_note, no reminder, no event
- agents: none; LLM calls: 1
- tool calls that ran: none
- memories stored: ['my bike service is due in January.']
- reply: 'Got it, I\'ll remember that: "my bike service is due in January."'
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### G07 turn 1: Note kar lo: gas cylinder agle hafte aayega.

- expected: add_note; no memory request confirmation
- agents: productivity; LLM calls: 2
- tool calls that ran: add_note({'text': 'gas cylinder agle hafte aayega.'}) -> {'id': 2, 'text': 'gas cylinder agle hafte aayega.'}
- memories stored: none
- reply: 'Note save kar diya.'
- written by: code; clock: 2026-11-30T09:00:00+05:30
- met: yes

### G08 turn 1: Mujhe yaad hai ki tumne bataya tha.

- expected: 0 tool calls
- agents: none; LLM calls: 1
- tool calls that ran: none
- memories stored: none
- reply: 'Aapne kaha tha, maine bataya tha. Kya aap chahte hain ki main kuch naya add karun?'
- written by: model (ollama, leo-qwen3); clock: 2026-11-30T09:00:00+05:30
- met: yes

