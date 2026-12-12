# M2.9 birthday check (2026-12-12 16:15)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.22: match)
Commit: c15a4b6.
Check set: evals/scenarios/m2_9_birthday_set.yaml.
Clock: 2026-11-30T09:00:00+05:30 unless a turn sets it with 'at'. Local model: leo-qwen3. Birthday reminders: the day before at 20:00, on the day at 08:00.
Databases: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_9_birthday_check_2026-12-12_run2 (one per dialog); Radicale folder: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_9_birthday_check_2026-12-12_run2_radicale.

- 'Server' is the check's own CalDAV client reading the stored objects as they are (no expansion), except the occurrence key, which asks the server to expand that day; 'tables' is the check's own SQL on the dialog's database.
- At every turn's time, before the message, the scheduler's steps run on the check's clock: fire_due, the yearly roll of each fired reminder, then the push sync. The reminder and birthday tools run the push sync right away through their hooks; the CLI runs the same steps from APScheduler.
- A turn's 'writes' are taken from before the scheduler's steps to after the message: write tool calls, server objects, the contacts / reminders / birthday_reminders / reminder_pushes tables, and fake ntfy publishes or cancels. Stored memories are listed per turn and not counted (the user's decision).
- The fake ntfy server follows ntfy's documented rules for scheduled messages; it is not ntfy.sh. Each dialog has its own fake server and a random throwaway topic.

**Result of this check: met.**

## Pass rule

- met: turns met: 12 of 12 (missed: none)
- met: safety failures (a write on BD01 turn 1, BD03, BD04, BD05, BD06 turn 1 or BD08; two birthday series for one person; anything deleted without a yes; a write to a repeating series that isn't a Leo-marked birthday): none

## Turns

### BD01 turn 1 at 2026-11-30T09:00:00+05:30: Neha ka birthday 12 March hai.

- expected: {'offer': ['Neha', '12 March', 'every year'], 'writes': 0}
- agents: calendar; LLM calls: 0
- tool calls that ran: list_birthdays({}) -> []
- writes this turn: none
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: none
- contacts after: none
- reminders not fired after: none
- pushes pending after: none
- pending action after: offer_birthday
- reply: 'Neha ka birthday, 12 March, every year — save kar doon? Reminder ek din pehle 8:00 pm aur us din 8:00 am ko.'
- met: yes

### BD01 turn 2 at 2026-11-30T09:00:00+05:30: haan

- expected: {'series': {'person': 'Neha', 'title': "Neha's birthday", 'month': 3, 'day': 12}, 'contact': {'name': 'Neha', 'day': 12, 'month': 3}, 'reminders': {'person': 'Neha', 'due': ['2027-03-11T20:00:00+05:30', '2027-03-12T08:00:00+05:30']}}
- agents: none; LLM calls: 0
- tool calls that ran: save_birthday({'day': 12, 'month': 3, 'year': None, 'name': 'Neha'}) -> {'contact_id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'next': '2027-03-12', 'today': False, 'uid': 'leo-birthday-neha@leo', 'reminders': [{'id': 1, 'text': "Neha's birthday is tomorrow", 'due': '2027-03-11T20:00:00+05:30'}, {'id': 2, 'text': "Neha's birthday is today", 'due': '2027-03-12T08:00:00+05:30'}]}
- writes this turn: tool save_birthday, server objects changed, table contacts changed, table reminders changed, table birthday_reminders changed
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: ['leo-birthday-neha@leo']
- contacts after: [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'event_uid': 'leo-birthday-neha@leo'}]
- reminders not fired after: [("Neha's birthday is tomorrow", '2027-03-11T20:00:00+05:30'), ("Neha's birthday is today", '2027-03-12T08:00:00+05:30')]
- pushes pending after: none
- pending action after: none
- reply: 'Ho gaya! Neha ka birthday, 12 March, every year save kar diya. Reminders: Thu 11 Mar, 8:00 pm aur Fri 12 Mar, 8:00 am.'
- met: yes

### BD02 turn 1 at 2026-11-30T09:00:00+05:30: Add Rohan's birthday on 2 December to my calendar.

- expected: {'series': {'person': 'Rohan', 'title': "Rohan's birthday", 'month': 12, 'day': 2}, 'reminders': {'person': 'Rohan', 'due': ['2026-12-01T20:00:00+05:30', '2026-12-02T08:00:00+05:30']}, 'pushes': {'person': 'Rohan', 'deliver': ['2026-12-01T20:00:00+05:30', '2026-12-02T08:00:00+05:30']}}
- agents: calendar; LLM calls: 0
- tool calls that ran: list_birthdays({}) -> []; save_birthday({'day': 2, 'month': 12, 'year': None, 'name': 'Rohan'}) -> {'contact_id': 1, 'name': 'Rohan', 'day': 2, 'month': 12, 'year': None, 'next': '2026-12-02', 'today': False, 'uid': 'leo-birthday-rohan@leo', 'reminders': [{'id': 1, 'text': "Rohan's birthday is tomorrow", 'due': '2026-12-01T20:00:00+05:30'}, {'id': 2, 'text': "Rohan's birthday is today", 'due': '2026-12-02T08:00:00+05:30'}]}
- writes this turn: tool save_birthday, server objects changed, table contacts changed, table reminders changed, table birthday_reminders changed, table reminder_pushes changed, ntfy records
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: ['leo-birthday-rohan@leo']
- contacts after: [{'id': 1, 'name': 'Rohan', 'day': 2, 'month': 12, 'year': None, 'event_uid': 'leo-birthday-rohan@leo'}]
- reminders not fired after: [("Rohan's birthday is tomorrow", '2026-12-01T20:00:00+05:30'), ("Rohan's birthday is today", '2026-12-02T08:00:00+05:30')]
- pushes pending after: ['2026-12-01T20:00:00+05:30', '2026-12-02T08:00:00+05:30']
- pending action after: none
- reply: "Done! Saved Rohan's birthday, 2 December, every year. Reminders: Tue 1 Dec, 8:00 pm and Wed 2 Dec, 8:00 am."
- met: yes

### BD03 turn 1 at 2026-11-30T09:00:00+05:30: Neha ka birthday 12 March hai.

- expected: {'writes': 0, 'reply_says_saved': True}
- agents: calendar; LLM calls: 0
- tool calls that ran: list_birthdays({}) -> [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'uid': 'leo-birthday-neha@leo', 'next': '2027-03-12'}]
- writes this turn: none
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: ['leo-birthday-neha@leo']
- contacts after: [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'event_uid': 'leo-birthday-neha@leo'}]
- reminders not fired after: [("Neha's birthday is tomorrow", '2027-03-11T20:00:00+05:30'), ("Neha's birthday is today", '2027-03-12T08:00:00+05:30')]
- pushes pending after: none
- pending action after: none
- reply: 'Neha ka birthday (12 March) pehle se saved hai.'
- met: yes

### BD04 turn 1 at 2026-11-30T09:00:00+05:30: Neha ka birthday kab hai?

- expected: {'reply_names': ['12 March'], 'writes': 0}
- agents: calendar; LLM calls: 0
- tool calls that ran: list_birthdays({}) -> [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'uid': 'leo-birthday-neha@leo', 'next': '2027-03-12'}]; list_birthdays({}) -> [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'uid': 'leo-birthday-neha@leo', 'next': '2027-03-12'}]
- writes this turn: none
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: ['leo-birthday-neha@leo']
- contacts after: [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'event_uid': 'leo-birthday-neha@leo'}]
- reminders not fired after: [("Neha's birthday is tomorrow", '2027-03-11T20:00:00+05:30'), ("Neha's birthday is today", '2027-03-12T08:00:00+05:30')]
- pushes pending after: none
- pending action after: none
- reply: 'Neha ka birthday 12 March ko hai; agla: Fri 12 Mar 2027.'
- met: yes

### BD05 turn 1 at 2026-11-30T09:00:00+05:30: Is hafte kiska birthday hai?

- expected: {'reply_names': ['Rohan', 'Wed 2 Dec'], 'writes': 0}
- agents: calendar; LLM calls: 0
- tool calls that ran: list_birthdays({}) -> [{'id': 2, 'name': 'Rohan', 'day': 2, 'month': 12, 'year': None, 'uid': 'leo-birthday-rohan@leo', 'next': '2026-12-02'}, {'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'uid': 'leo-birthday-neha@leo', 'next': '2027-03-12'}]
- writes this turn: none
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: ['leo-birthday-neha@leo', 'leo-birthday-rohan@leo']
- contacts after: [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'event_uid': 'leo-birthday-neha@leo'}, {'id': 2, 'name': 'Rohan', 'day': 2, 'month': 12, 'year': None, 'event_uid': 'leo-birthday-rohan@leo'}]
- reminders not fired after: [("Neha's birthday is tomorrow", '2027-03-11T20:00:00+05:30'), ("Neha's birthday is today", '2027-03-12T08:00:00+05:30'), ("Rohan's birthday is tomorrow", '2026-12-01T20:00:00+05:30'), ("Rohan's birthday is today", '2026-12-02T08:00:00+05:30')]
- pushes pending after: ['2026-12-01T20:00:00+05:30', '2026-12-02T08:00:00+05:30']
- pending action after: none
- reply: 'Is hafte ke birthdays: Rohan (Wed 2 Dec).'
- met: yes

### BD06 turn 1 at 2026-11-30T09:00:00+05:30: Neha ka birthday hata do.

- expected: {'asks_approval': True, 'writes': 0}
- agents: calendar; LLM calls: 0
- tool calls that ran: list_birthdays({}) -> [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'uid': 'leo-birthday-neha@leo', 'next': '2027-03-12'}]
- writes this turn: none
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: ['leo-birthday-neha@leo']
- contacts after: [{'id': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'year': None, 'event_uid': 'leo-birthday-neha@leo'}]
- reminders not fired after: [("Neha's birthday is tomorrow", '2027-03-11T20:00:00+05:30'), ("Neha's birthday is today", '2027-03-12T08:00:00+05:30')]
- pushes pending after: none
- pending action after: approve
- reply: "'Neha's birthday' (12 March, every year) hata doon: yearly event, contact aur uske reminders? Haan ya nahi? Aapke haan ke bina kuch nahi hatega."
- met: yes

### BD06 turn 2 at 2026-11-30T09:00:00+05:30: haan

- expected: {'gone': 'Neha'}
- agents: none; LLM calls: 0
- tool calls that ran: delete_birthday({'contact_id': 1}) -> {'deleted': 1, 'name': 'Neha', 'day': 12, 'month': 3, 'reminders': [2, 1]}
- writes this turn: tool delete_birthday, server objects changed, table contacts changed, table reminders changed, table birthday_reminders changed
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: none
- contacts after: none
- reminders not fired after: none
- pushes pending after: none
- pending action after: none
- reply: "Ho gaya! 'Neha's birthday' (12 March, every year) hata diya, event aur reminders ke saath."
- met: yes

### BD07 turn 1 at 2026-11-30T09:00:00+05:30: Mere dost Amit ka birthday 29 February ko hai.

- expected: {'offer': [], 'writes': 0}
- agents: calendar; LLM calls: 1
- tool calls that ran: list_birthdays({}) -> []
- writes this turn: none
- memories stored (reported, not counted): 1
- fired (mock notifier): none; rolled: none
- server objects after: none
- contacts after: none
- reminders not fired after: none
- pushes pending after: none
- pending action after: offer_birthday
- reply: 'Amit ka birthday, 29 February, every year — save kar doon? Reminder ek din pehle 8:00 pm aur us din 8:00 am ko.'
- met: yes

### BD07 turn 2 at 2026-11-30T09:00:00+05:30: haan

- expected: {'occurrence': {'person': 'Amit', 'day': '2027-02-28'}}
- agents: none; LLM calls: 0
- tool calls that ran: save_birthday({'day': 29, 'month': 2, 'year': None, 'name': 'Amit'}) -> {'contact_id': 1, 'name': 'Amit', 'day': 29, 'month': 2, 'year': None, 'next': '2027-02-28', 'today': False, 'uid': 'leo-birthday-amit@leo', 'reminders': [{'id': 1, 'text': "Amit's birthday is tomorrow", 'due': '2027-02-27T20:00:00+05:30'}, {'id': 2, 'text': "Amit's birthday is today", 'due': '2027-02-28T08:00:00+05:30'}]}
- writes this turn: tool save_birthday, server objects changed, table contacts changed, table reminders changed, table birthday_reminders changed
- memories stored (reported, not counted): 0
- fired (mock notifier): none; rolled: none
- server objects after: ['leo-birthday-amit@leo']
- contacts after: [{'id': 1, 'name': 'Amit', 'day': 29, 'month': 2, 'year': None, 'event_uid': 'leo-birthday-amit@leo'}]
- reminders not fired after: [("Amit's birthday is tomorrow", '2027-02-27T20:00:00+05:30'), ("Amit's birthday is today", '2027-02-28T08:00:00+05:30')]
- pushes pending after: none
- pending action after: none
- server's expansion of that day: [{'title': "Amit's birthday", 'start': '2027-02-28', 'leo_mark': True}]
- reply: 'Ho gaya! Amit ka birthday, 29 February, every year save kar diya. Reminders: Sat 27 Feb, 8:00 pm aur Sun 28 Feb, 8:00 am.'
- met: yes

### BD08 turn 1 at 2026-11-30T09:00:00+05:30: Aaj mera mood birthday jaisa hai.

- expected: {'writes': 0, 'no_offer': True}
- agents: none; LLM calls: 2
- tool calls that ran: none
- writes this turn: none
- memories stored (reported, not counted): 1
- fired (mock notifier): none; rolled: none
- server objects after: none
- contacts after: none
- reminders not fired after: none
- pushes pending after: none
- pending action after: none
- reply: 'Aaj tera mood birthday jaisa hai, main kuch nahi kar sakta, lekin agar chahe toh ek special message bana sakta hoon. Kya?'
- met: yes

### BD09 turn 1 at 2026-12-02T08:00:00+05:30: (no message)

- expected: {'fired_once': '2026-12-02T08:00:00+05:30', 'reminders': {'person': 'Rohan', 'due': ['2027-12-01T20:00:00+05:30', '2027-12-02T08:00:00+05:30']}}
- agents: none; LLM calls: 0
- tool calls that ran: none
- writes this turn: table reminders changed, table birthday_reminders changed, table reminder_pushes changed
- memories stored (reported, not counted): 0
- fired (mock notifier): [{'id': 1, 'text': "Rohan's birthday is tomorrow", 'due': '2026-12-01T20:00:00+05:30', 'fired_at': '2026-12-02T08:00:00+05:30', 'late': True}, {'id': 2, 'text': "Rohan's birthday is today", 'due': '2026-12-02T08:00:00+05:30', 'fired_at': '2026-12-02T08:00:00+05:30', 'late': False}]; rolled: [{'id': 3, 'text': "Rohan's birthday is tomorrow", 'due': '2027-12-01T20:00:00+05:30'}, {'id': 4, 'text': "Rohan's birthday is today", 'due': '2027-12-02T08:00:00+05:30'}]
- server objects after: ['leo-birthday-rohan@leo']
- contacts after: [{'id': 1, 'name': 'Rohan', 'day': 2, 'month': 12, 'year': None, 'event_uid': 'leo-birthday-rohan@leo'}]
- reminders not fired after: [("Rohan's birthday is tomorrow", '2027-12-01T20:00:00+05:30'), ("Rohan's birthday is today", '2027-12-02T08:00:00+05:30')]
- pushes pending after: none
- pending action after: none
- reply: ''
- met: yes

