"""Argument schemas for the reminder tools (M2.7, architecture section 9).

Shared by the real SQLite tools and the mock tools. The model is never
offered set_reminder, move_reminder or delete_reminder (the user's rule): code fills every
argument (leo/agents/reminder_request.py). A due time with no time zone is
read as IST, as the calendar's are.
"""

from pydantic import Field

from leo.tools.base import ToolArgs
from leo.tools.calendar_args import IstDatetime


class SetReminderArgs(ToolArgs):
    """Arguments for set_reminder: what to remind about, and when (IST)."""

    text: str = Field(min_length=1, max_length=200)
    due: IstDatetime


class ListRemindersArgs(ToolArgs):
    """Arguments for list_reminders: none (every reminder not yet fired)."""


class DeleteReminderArgs(ToolArgs):
    """Arguments for delete_reminder (🔴): the id of the reminder to remove."""

    reminder_id: int = Field(ge=1)


class MoveReminderArgs(ToolArgs):
    """Arguments for move_reminder: the reminder's id and its new due time (IST)."""

    reminder_id: int = Field(ge=1)
    due: IstDatetime
