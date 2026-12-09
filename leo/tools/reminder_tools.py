"""Names, descriptions and tiers of the 4 reminder tools (M2.7, section 9).

set_reminder is 🟡 (it runs, the reply says so; undo comes later),
move_reminder 🟡 (M2.7 follow-up: the answer to "Did you mean 1:00 pm?" moves
the reminder just set; a reminder that has already fired is not moved),
list_reminders 🟢 and read-only, delete_reminder 🔴: it runs only after the
user's yes (leo/graph/approval.py). Only code calls set_reminder, move_reminder
and delete_reminder (leo/agents/reminder_request.py, leo/graph/time_answer.py);
no model is offered them.
The real and mock versions use this one list, so they can never drift apart.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

from leo.config import load_config
from leo.tools.base import Tier, Tool
from leo.tools.reminder_args import (
    DeleteReminderArgs,
    ListRemindersArgs,
    MoveReminderArgs,
    SetReminderArgs,
)

ZONE = ZoneInfo(load_config().language.timezone)

# name -> (description, argument schema, tier)
SPECS = {
    "set_reminder": ("Set a reminder: its text and due time.", SetReminderArgs, Tier.NOTIFY),
    "list_reminders": ("List the reminders that have not fired yet, soonest first.",
                       ListRemindersArgs, Tier.SAFE),
    "move_reminder": ("Move one reminder that has not fired to a new due time.",
                      MoveReminderArgs, Tier.NOTIFY),
    "delete_reminder": ("Remove one reminder by its id (only after the user's yes).",
                        DeleteReminderArgs, Tier.CONFIRM),
}


# A due time as IST ISO text to the second, e.g. "2026-11-30T13:00:00+05:30".
def ist_text(when: datetime) -> str:
    return when.astimezone(ZONE).isoformat(timespec="seconds")


# Turn a name -> function dict into the 4 Tool objects.
def make_tools(functions: dict) -> list[Tool]:
    if set(functions) != set(SPECS):
        raise ValueError(f"functions must be exactly {sorted(SPECS)}")
    return [Tool(name=name, description=description, args_model=args_model, tier=tier,
                 fn=functions[name], read_only=name == "list_reminders")
            for name, (description, args_model, tier) in SPECS.items()]
