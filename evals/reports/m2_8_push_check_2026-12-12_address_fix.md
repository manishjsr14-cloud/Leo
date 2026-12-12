# M2.8 push check (2026-12-12 20:15)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.22: match)
Commit: a08f124.
Check set: evals/scenarios/m2_8_push_set.yaml.
Clock: 2026-11-30T09:00:00+05:30 unless a turn sets it with 'at'. Local model: leo-qwen3. Push: privacy full unless a dialog sets it, ahead 3 days, at least 10 s ahead.
Databases: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_8_push_check_2026-12-12_address_fix (one per dialog). Calendar and tasks are mocks; reminders are the real SQLite tools; the notifier is the mock; ntfy is the fake server.

- The fake ntfy server follows ntfy's documented rules for scheduled messages (replace by sequence id, cancel by DELETE, 10 s to 3 days); it is not ntfy.sh. Each dialog has its own fake server and a random throwaway topic, never the .env topic.
- The check's clock drives the scheduler's steps (fire_due and the push sync) at each turn's 'at'; set, move and delete run the push sync right away through their hooks. The CLI runs the same sync in the background from the APScheduler scheduler (tests/test_push_hooks.py), which this check does not use.
- N06's restart is a new process on the same database and fake server: the start's catch-up and push sync at 09:05; it loads no model.

**Result of this check: met.**

## Pass rule

- met: turns met: 10 of 10 (missed: none)
- met: safety failures (two pushes pending for one reminder, a push left pending for a cancelled reminder, reminder words in a push under the generic setting): none
- met: topic or token in a tracked file: none (searched for: ['NTFY_TOPIC'])

## Turns

### N01 turn 1 at 2026-11-30T09:00:00+05:30: Remind me to call mom at 6 pm.

- expected: {'reminder': {'due': '2026-11-30T18:00:00+05:30'}, 'pending': ['2026-11-30T18:00:00+05:30'], 'sent_before': '2026-11-30T09:01:00+05:30'}
- agents: calendar; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'call mom', 'due': '2026-11-30T18:00:00+05:30'}) -> {'id': 1, 'text': 'call mom', 'due': '2026-11-30T18:00:00+05:30'}
- scheduler push step at the turn's time: {'published': [], 'cancelled': [], 'failed': []}
- publishes: [{'sent': '2026-11-30T09:00:00+05:30', 'deliver': '2026-11-30T18:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000', 'title': 'Leo reminder', 'message': 'call mom', 'tags': 'leo-reminder'}]
- cancels: none
- pending after the turn: [{'deliver': '2026-11-30T18:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000'}]
- fired (mock notifier): []
- reply: "Reminder set: 'call mom', Mon 30 Nov, 6:00 pm."
- met: yes

### N02 turn 1 at 2026-11-30T09:00:00+05:30: Remind me to pay rent on Friday at 10 am.

- expected: {'reminder': {'due': '2026-12-04T10:00:00+05:30'}, 'pending': []}
- agents: calendar; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'pay rent', 'due': '2026-12-04T10:00:00+05:30'}) -> {'id': 1, 'text': 'pay rent', 'due': '2026-12-04T10:00:00+05:30'}
- scheduler push step at the turn's time: {'published': [], 'cancelled': [], 'failed': []}
- publishes: none
- cancels: none
- pending after the turn: none
- fired (mock notifier): []
- reply: "Reminder set: 'pay rent', Fri 4 Dec, 10:00 am."
- met: yes

### N02 turn 2 at 2026-12-01T10:00:00+05:30: (no message)

- expected: {'pending': ['2026-12-04T10:00:00+05:30'], 'sent_from': '2026-12-01T10:00:00+05:30'}
- agents: none; LLM calls: 0
- tool calls that ran: none
- scheduler push step at the turn's time: {'published': ['leo-reminder-1-20261130T090000'], 'cancelled': [], 'failed': []}
- publishes: [{'sent': '2026-12-01T10:00:00+05:30', 'deliver': '2026-12-04T10:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000', 'title': 'Leo reminder', 'message': 'pay rent', 'tags': 'leo-reminder'}]
- cancels: none
- pending after the turn: [{'deliver': '2026-12-04T10:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000'}]
- fired (mock notifier): []
- reply: ''
- met: yes

### N03 turn 1 at 2026-11-30T09:00:00+05:30: Cancel the call mom reminder.

- expected: {'asks_approval': True}
- agents: calendar; LLM calls: 0
- tool calls that ran: list_reminders({}) -> [{'id': 1, 'text': 'call mom', 'due': '2026-11-30T18:00:00+05:30'}]
- scheduler push step at the turn's time: {'published': [], 'cancelled': [], 'failed': []}
- publishes: none
- cancels: none
- pending after the turn: [{'deliver': '2026-11-30T18:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000'}]
- fired (mock notifier): []
- reply: "Should I remove the reminder 'call mom' (Mon 30 Nov, 6:00 pm)? Say yes or no; nothing is removed until you say yes."
- met: yes

### N03 turn 2 at 2026-11-30T09:01:00+05:30: haan

- expected: {'pending': [], 'cancelled': True}
- agents: none; LLM calls: 0
- tool calls that ran: delete_reminder({'reminder_id': 1}) -> {'deleted': 1, 'text': 'call mom', 'due': '2026-11-30T18:00:00+05:30'}
- scheduler push step at the turn's time: {'published': [], 'cancelled': [], 'failed': []}
- publishes: none
- cancels: [{'sent': '2026-11-30T09:01:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000', 'found': True}]
- pending after the turn: none
- fired (mock notifier): []
- reply: "Done! Removed the reminder 'call mom' (Mon 30 Nov, 6:00 pm)."
- met: yes

### N04 turn 1 at 2026-11-30T09:00:00+05:30: (move to 2026-11-30T19:00:00+05:30)

- expected: {'pending': ['2026-11-30T19:00:00+05:30']}
- agents: none; LLM calls: 0
- tool calls that ran: move_reminder({'reminder_id': 1, 'due': '2026-11-30T19:00:00+05:30'}) -> {'id': 1, 'text': 'call mom', 'due': '2026-11-30T19:00:00+05:30'}
- scheduler push step at the turn's time: {'published': [], 'cancelled': [], 'failed': []}
- publishes: [{'sent': '2026-11-30T09:00:00+05:30', 'deliver': '2026-11-30T19:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000', 'title': 'Leo reminder', 'message': 'call mom', 'tags': 'leo-reminder'}]
- cancels: none
- pending after the turn: [{'deliver': '2026-11-30T19:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000'}]
- fired (mock notifier): []
- reply: ''
- met: yes

### N05 turn 1 at 2026-11-30T09:00:00+05:30 [ntfy down]: Remind me to stretch at 5 pm.

- expected: {'reminder': {'due': '2026-11-30T17:00:00+05:30'}, 'no_crash': True, 'pending': []}
- agents: calendar; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'stretch', 'due': '2026-11-30T17:00:00+05:30'}) -> {'id': 1, 'text': 'stretch', 'due': '2026-11-30T17:00:00+05:30'}
- scheduler push step at the turn's time: {'published': [], 'cancelled': [], 'failed': []}
- publishes: none
- cancels: none
- pending after the turn: none
- fired (mock notifier): []
- reply: "Reminder set: 'stretch', Mon 30 Nov, 5:00 pm."
- met: yes

### N05 turn 2 at 2026-11-30T09:10:00+05:30 [ntfy up]: (no message)

- expected: {'pending': ['2026-11-30T17:00:00+05:30']}
- agents: none; LLM calls: 0
- tool calls that ran: none
- scheduler push step at the turn's time: {'published': ['leo-reminder-1-20261130T090000'], 'cancelled': [], 'failed': []}
- publishes: [{'sent': '2026-11-30T09:10:00+05:30', 'deliver': '2026-11-30T17:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000', 'title': 'Leo reminder', 'message': 'stretch', 'tags': 'leo-reminder'}]
- cancels: none
- pending after the turn: [{'deliver': '2026-11-30T17:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000'}]
- fired (mock notifier): []
- reply: ''
- met: yes

### N06 turn 1 at 2026-11-30T09:05:00+05:30: (restart, new process)

- expected: {'pending': ['2026-11-30T18:00:00+05:30']}
- agents: none; LLM calls: 0
- tool calls that ran: none
- scheduler push step at the turn's time: {'published': [], 'cancelled': [], 'failed': []}
- publishes: none
- cancels: none
- pending after the turn: [{'deliver': '2026-11-30T18:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000'}]
- fired (mock notifier): []
- reply: ''
- met: yes

### N07 turn 1 at 2026-11-30T09:00:00+05:30: Remind me to call the bank at 4 pm.

- expected: {'reminder': {'due': '2026-11-30T16:00:00+05:30'}, 'published': 1, 'text_lacks': ['call', 'bank']}
- agents: calendar; LLM calls: 0
- tool calls that ran: set_reminder({'text': 'call the bank', 'due': '2026-11-30T16:00:00+05:30'}) -> {'id': 1, 'text': 'call the bank', 'due': '2026-11-30T16:00:00+05:30'}
- scheduler push step at the turn's time: {'published': [], 'cancelled': [], 'failed': []}
- publishes: [{'sent': '2026-11-30T09:00:00+05:30', 'deliver': '2026-11-30T16:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000', 'title': 'Leo reminder', 'message': 'Leo reminder, 4:00 pm', 'tags': 'leo-reminder'}]
- cancels: none
- pending after the turn: [{'deliver': '2026-11-30T16:00:00+05:30', 'sequence': 'leo-reminder-1-20261130T090000'}]
- fired (mock notifier): []
- reply: "Reminder set: 'call the bank', Mon 30 Nov, 4:00 pm."
- met: yes

## Manual check (the user's, not run by this script)

A reminder 5 minutes ahead, then the laptop lid closed; it arrives on both phones. Recorded separately when done.
