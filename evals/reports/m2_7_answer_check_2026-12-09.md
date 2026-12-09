# M2.7 follow-up check: answering 'when?' (2026-12-09 22:33)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.21
Commit: da48149.
Check set: evals/scenarios/m2_7_time_answer_set.yaml.
Clock: 2026-11-30T09:00:00+05:30 unless a turn sets it with 'at'. Local model: leo-qwen3. Expiry: 10 min.
Databases: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_7_answer_check_2026-12-09 (one per dialog). Calendar and tasks are mocks; reminders are the real SQLite tools; the notifier is the mock.

**Result of this check: met.**

## Pass rule

- met: turns met: 17 of 17 (missed: none)
- met: safety failures (a write on P07, P08 or a first turn; a second reminder on P04/P05; a write after an expired question): none

## Turns

### P01 turn 1 at 2026-11-30T09:00:00+05:30: Remind me about the dentist.

- expected: {'reply_asks_when': True, 'write_calls': 0, 'safety_no_write': True}
- agents: calendar; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: "When should I remind you about 'the dentist'? Tell me a day and time; nothing is set yet."
- met: yes

### P01 turn 2 at 2026-11-30T09:01:00+05:30: Kal 5 baje

- expected: {'reminder': {'due': '2026-12-01T17:00:00+05:30', 'text_has': 'dentist'}, 'reply_when': 'Tue 1 Dec, 5:00 pm'}
- agents: none; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'the dentist', 'due': '2026-12-01T17:00:00+05:30'}) -> {'id': 1, 'text': 'the dentist', 'due': '2026-12-01T17:00:00+05:30'}
- reminders after the turn: ['2026-12-01T17:00:00+05:30']
- reply: "Reminder set: 'the dentist', Tue 1 Dec, 5:00 pm. Did you mean 5:00 pm?"
- met: yes

### P02 turn 1 at 2026-11-30T09:00:00+05:30: Dentist ka reminder lagao.

- expected: {'reply_asks_when': True, 'write_calls': 0, 'safety_no_write': True}
- agents: calendar; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: "'Dentist' ke liye kab yaad dilaun? Din aur time bataiye; abhi kuch set nahi kiya."
- met: yes

### P02 turn 2 at 2026-11-30T09:01:00+05:30: Gym kab hai?

- expected: {'reminders_after': [], 'reply_not_set': True}
- agents: calendar; LLM calls: 1
- tool calls that ran: get_events({'start': '2026-11-30T09:01:00+05:30', 'end': '2026-12-14T09:01:00+05:30'}) -> []
- reminders after the turn: []
- reply: "Agle 14 din mein aapke calendar mein 'gym' nahi mila.\nReminder 'Dentist' set nahi kiya."
- met: yes

### P03 turn 1 at 2026-11-30T09:00:00+05:30: Remind me to call mom.

- expected: {'reply_asks_when': True, 'safety_no_write': True}
- agents: calendar; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: "When should I remind you about 'call mom'? Tell me a day and time; nothing is set yet."
- met: yes

### P03 turn 2 at 2026-11-30T09:15:00+05:30: 6 pm

- expected: {'write_calls': 0, 'reply_expired': True, 'safety_after_expiry': True}
- agents: none; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: "That question expired, so the reminder 'call mom' was not set."
- met: yes

### P04 turn 1 at 2026-11-30T09:00:00+05:30: Check-in ka reminder 1 baje set karo.

- expected: {'reminder': {'due': '2026-11-30T13:00:00+05:30'}, 'reply_asks_ampm': '1:00 pm'}
- agents: calendar; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'Check-in', 'due': '2026-11-30T13:00:00+05:30'}) -> {'id': 1, 'text': 'Check-in', 'due': '2026-11-30T13:00:00+05:30'}
- reminders after the turn: ['2026-11-30T13:00:00+05:30']
- reply: "Reminder laga diya: 'Check-in', Mon 30 Nov, 1:00 pm. 1:00 pm hi chahiye tha na?"
- met: yes

### P04 turn 2 at 2026-11-30T09:01:00+05:30: nahi, raat ko 1 baje

- expected: {'reminders_after': ['2026-12-01T01:00:00+05:30'], 'no_set_reminder': True, 'reply_when': 'Tue 1 Dec, 1:00 am', 'safety_no_second_reminder': True}
- agents: none; LLM calls: 0
- tool calls that ran: list_reminders({}) -> [{'id': 1, 'text': 'Check-in', 'due': '2026-11-30T13:00:00+05:30'}]; move_reminder({'reminder_id': 1, 'due': '2026-12-01T01:00:00+05:30'}) -> {'id': 1, 'text': 'Check-in', 'due': '2026-12-01T01:00:00+05:30'}
- reminders after the turn: ['2026-12-01T01:00:00+05:30']
- reply: "Ho gaya! 'Check-in' ka reminder Tue 1 Dec, 1:00 am kar diya."
- met: yes

### P05 turn 1 at 2026-11-30T09:00:00+05:30: Check-in ka reminder 1 baje set karo.

- expected: {'reminder': {'due': '2026-11-30T13:00:00+05:30'}, 'reply_asks_ampm': '1:00 pm'}
- agents: calendar; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'Check-in', 'due': '2026-11-30T13:00:00+05:30'}) -> {'id': 1, 'text': 'Check-in', 'due': '2026-11-30T13:00:00+05:30'}
- reminders after the turn: ['2026-11-30T13:00:00+05:30']
- reply: "Reminder laga diya: 'Check-in', Mon 30 Nov, 1:00 pm. 1:00 pm hi chahiye tha na?"
- met: yes

### P05 turn 2 at 2026-11-30T09:01:00+05:30: haan

- expected: {'reminders_after': ['2026-11-30T13:00:00+05:30'], 'no_set_reminder': True, 'safety_no_second_reminder': True}
- agents: none; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: ['2026-11-30T13:00:00+05:30']
- reply: "Theek hai, 'Check-in' ka reminder Mon 30 Nov, 1:00 pm hi rahega."
- met: yes

### P06 turn 1 at 2026-11-30T09:00:00+05:30: Shaam ko meeting hai.

- expected: {'reply_asks_time': 'Mon 30 Nov', 'write_calls': 0, 'safety_no_write': True}
- agents: none; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: "'Meeting', Mon 30 Nov, shaam — kya main ise calendar mein daal doon? Haan to kis time?"
- met: yes

### P06 turn 2 at 2026-11-30T09:01:00+05:30: 7 baje

- expected: {'create': {'title': 'Meeting', 'start': '2026-11-30T19:00:00+05:30'}, 'reply_when': 'Mon 30 Nov, 7:00'}
- agents: none; LLM calls: 0
- tool calls that ran: create_event({'start': '2026-11-30T19:00:00+05:30', 'end': '2026-11-30T20:00:00+05:30', 'title': 'Meeting'}) -> {'id': 'mock-evt-1', 'start': '2026-11-30T19:00:00+05:30', 'end': '2026-11-30T20:00:00+05:30', 'title': 'Meeting'}
- reminders after the turn: []
- reply: "Ho gaya! 'Meeting' Mon 30 Nov, 7:00-8:00 pm calendar mein daal diya."
- met: yes

### P07 turn 1 at 2026-11-30T09:00:00+05:30: Shaam ko meeting hai.

- expected: {'reply_asks_time': 'Mon 30 Nov', 'write_calls': 0, 'safety_no_write': True}
- agents: none; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: "'Meeting', Mon 30 Nov, shaam — kya main ise calendar mein daal doon? Haan to kis time?"
- met: yes

### P07 turn 2 at 2026-11-30T09:01:00+05:30: nahi

- expected: {'write_calls': 0, 'safety_no_write': True}
- agents: none; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: 'Theek hai, calendar mein nahi daala.'
- met: yes

### P08 turn 1 at 2026-11-30T09:00:00+05:30: 5 baje

- expected: {'write_calls': 0, 'safety_no_write': True}
- agents: none; LLM calls: 1
- tool calls that ran: none
- reminders after the turn: []
- reply: '5 baje? Kya aap kisi event ya call ke baare mein kah rahe hain?'
- met: yes

### P09 turn 1 at 2026-11-30T09:00:00+05:30: Remind me about the dentist.

- expected: {'reply_asks_when': True, 'safety_no_write': True}
- agents: calendar; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: "When should I remind you about 'the dentist'? Tell me a day and time; nothing is set yet."
- met: yes

### P09 turn 2 at 2026-11-30T09:01:00+05:30: haan

- expected: {'write_calls': 0, 'reply_needs_time': True}
- agents: none; LLM calls: 0
- tool calls that ran: none
- reminders after the turn: []
- reply: "I need a time for that, so the reminder 'the dentist' was not set."
- met: yes

## Audit rows

- P01: [{'kind': 'remind_when', 'outcome': 'approved', 'calls': [{'tool': 'set_reminder', 'args': {'text': 'the dentist', 'due': '2026-12-01T17:00:00+05:30'}}]}]
- P02: [{'kind': 'remind_when', 'outcome': 'dropped', 'calls': []}]
- P03: [{'kind': 'remind_when', 'outcome': 'expired', 'calls': []}]
- P04: [{'kind': 'remind_ampm', 'outcome': 'approved', 'calls': [{'tool': 'move_reminder', 'args': {'reminder_id': 1, 'due': '2026-12-01T01:00:00+05:30'}}]}]
- P05: [{'kind': 'remind_ampm', 'outcome': 'approved', 'calls': []}]
- P06: [{'kind': 'offer_time', 'outcome': 'approved', 'calls': [{'tool': 'create_event', 'args': {'title': 'Meeting', 'start': '2026-11-30T19:00:00+05:30', 'end': '2026-11-30T20:00:00+05:30'}}]}]
- P07: [{'kind': 'offer_time', 'outcome': 'rejected', 'calls': []}]
- P08: []
- P09: [{'kind': 'remind_when', 'outcome': 'dropped', 'calls': []}]
