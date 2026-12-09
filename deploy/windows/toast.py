"""Show a Windows toast notification (M2.7): the only Windows-specific reminder code.

Loaded by leo/reminders/notify.py when config.yaml reminders.notifier is
"windows". win11toast's notify() returns at once (toast() would wait for the
user to dismiss it), so a reminder never blocks the scheduler.
"""


# Show one toast with a title and a line of text.
def show(title: str, body: str) -> None:
    from win11toast import notify

    notify(title, body)
