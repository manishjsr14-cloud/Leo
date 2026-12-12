"""Argument schemas for the birthday tools (M2.9, architecture section 9.3).

Shared by the real tools and the mock tools. Code fills every argument
(leo/agents/birthday_request.py); no model is offered these tools.
"""

from pydantic import Field, model_validator

from leo.language.birthday_words import valid_day
from leo.tools.base import ToolArgs


class BirthdayDay(ToolArgs):
    """A birthday's day and month (29 February allowed), and the year of birth if known."""

    day: int = Field(ge=1, le=31)
    month: int = Field(ge=1, le=12)
    year: int | None = Field(default=None, ge=1900, le=2100)

    # Reject a day the month never has (31 April, 30 February).
    @model_validator(mode="after")
    def real_day(self):
        if not valid_day(self.day, self.month):
            raise ValueError("no such day in that month")
        return self


class SaveBirthdayArgs(BirthdayDay):
    """Arguments for save_birthday: the person's one-word name and the day."""

    name: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z]+$")


class ChangeBirthdayArgs(BirthdayDay):
    """Arguments for change_birthday (🔴): the contact's id and the new day."""

    contact_id: int = Field(ge=1)


class ListBirthdaysArgs(ToolArgs):
    """Arguments for list_birthdays: none (every saved birthday)."""


class DeleteBirthdayArgs(ToolArgs):
    """Arguments for delete_birthday (🔴): the contact's id."""

    contact_id: int = Field(ge=1)
