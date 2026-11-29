"""Argument schemas for the calendar tools (architecture sections 9 and 12.3).

Shared by the mock calendar now and the real Radicale calendar later (M2).
An end must come after its start. A time without a time zone, from either
model, is read as language.timezone (IST) instead of being rejected (Groq fix
round: Groq wrote "2026-11-30T16:00:00", m2_4_groq_smoke_diagnosis_2026-11-29.md).
"""

from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, Field, model_validator

from leo.config import load_config
from leo.tools.base import ToolArgs

ZONE = ZoneInfo(load_config().language.timezone)


# A time with no time zone is taken as IST; one with a zone is kept as it is.
def assume_ist(value: datetime) -> datetime:
    return value.replace(tzinfo=ZONE) if value.tzinfo is None else value


IstDatetime = Annotated[datetime, AfterValidator(assume_ist)]


class TimeRange(ToolArgs):
    """A start and end time (IST when no time zone is given), end after start."""

    start: IstDatetime
    end: IstDatetime

    # Reject a range whose end is not after its start.
    @model_validator(mode="after")
    def end_after_start(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self


class GetEventsArgs(TimeRange):
    """Arguments for get_events: the time range to look at."""


class CreateEventArgs(TimeRange):
    """Arguments for create_event: a title plus the event's start and end."""

    title: str = Field(min_length=1)


class CancelEventArgs(ToolArgs):
    """Arguments for cancel_event: the id of the event to cancel."""

    event_id: str = Field(min_length=1)


class FindFreeSlotsArgs(TimeRange):
    """Arguments for find_free_slots: the time range to search for free time."""


class MoveEventArgs(TimeRange):
    """Arguments for move_event: the event's id and its new start and end."""

    event_id: str = Field(min_length=1)
