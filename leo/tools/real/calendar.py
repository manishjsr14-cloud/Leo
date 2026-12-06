"""The real calendar: Leo's five calendar tools on a Radicale server over CalDAV (M2.6).

Same names, tiers, argument models and result shapes as the mock calendar
(leo/tools/mock/calendar.py), so the agents, the lookup and the approval node
do not change; config.yaml calendar.backend picks one (leo/cli_setup.py).
  - get_events: the events in the range, repeating events expanded to their
    occurrences (caldav's expand), times in IST, all-day events as all-day;
  - find_free_slots: the free gaps (all-day events do not block them) and
    the all-day events on those days (leo/tools/calendar_gaps.py);
  - create_event: a new VEVENT with a fresh UID, times with TZID Asia/Kolkata;
  - move_event: the same UID with new times; refused for a repeating event,
    an occurrence of one, or an all-day event (NotSupported);
  - cancel_event (🔴, only after the user's yes): deletes the object; refused
    for a repeating event or an occurrence of one.
When the server cannot be reached every tool raises Unreachable: no
fallback to the mock and no invented events. The real reason (refused,
timeout, auth, ...) is logged and kept in the error; the reply is the same.
The connection (and the unreachable reasons) is leo/tools/real/calendar_server.py.
Every call that ran is appended to `log`, as the mock tools do.
"""

from collections.abc import Callable

import caldav
from caldav.lib import error as dav_error

from leo.config import RadicaleConfig
from leo.tools.base import (
    NotSupported,
    Tier,
    Tool,
    ToolArgs,
    ToolCall,
    ToolError,
)
from leo.tools.calendar_args import (
    CancelEventArgs,
    CreateEventArgs,
    FindFreeSlotsArgs,
    GetEventsArgs,
    MoveEventArgs,
)
from leo.tools.calendar_gaps import events_between, free_time
from leo.tools.real import calendar_ics as ics
from leo.tools.real.calendar_server import calendar_server


# Build the five calendar tools on the Radicale calendar `config.calendar`.
# `client` makes the CalDAV client (a test may pass another).
def radicale_calendar_tools(config: RadicaleConfig, user: str, password: str,
                            log: list[ToolCall], client: Callable = caldav.DAVClient,
                            ) -> list[Tool]:
    server = calendar_server(config, user, password, client)

    # Add one call to the log, with the arguments as plain JSON values.
    def record(name: str, args: ToolArgs, result):
        log.append(ToolCall(tool=name, args=args.model_dump(mode="json"), result=result))
        return result

    # Every event (occurrences expanded) overlapping start..end, in start order.
    def listed(start, end) -> list[dict]:
        with server() as calendar:
            found = calendar.search(start=start, end=end, event=True, expand=True)
            events = [ics.event_dict(c) for o in found
                      for c in o.icalendar_instance.walk("VEVENT")]
        return events_between(events, start, end)

    # The stored object for an event id, refused if it repeats (or, for a move, is all-day).
    def stored(event_id: str, moving: bool):
        if ics.is_occurrence_id(event_id):
            raise NotSupported("repeating", event_id)
        with server() as calendar:
            try:
                obj = calendar.event_by_uid(event_id)
                if not obj.data:  # caldav may return it unloaded
                    obj.load()
            except dav_error.NotFoundError:
                raise ToolError(f"no event with id {event_id!r}") from None
            text = obj.data
        if any(ics.repeats(c) for c in ics.vevents(text)):
            raise NotSupported("repeating", event_id)
        if moving and ics.stored_all_day(text):
            raise NotSupported("all_day", event_id)
        return obj, text

    # The events in the asked range.
    def get_events(args: GetEventsArgs) -> list[dict]:
        return record("get_events", args, listed(args.start, args.end))

    # The free gaps in the asked range, then its all-day events.
    def find_free_slots(args: FindFreeSlotsArgs) -> list[dict]:
        return record("find_free_slots", args,
                      free_time(listed(args.start, args.end), args.start, args.end))

    # Create the event and return it with its new id.
    def create_event(args: CreateEventArgs) -> dict:
        uid, text = ics.new_event_ics(args.title, args.start, args.end)
        with server() as calendar:
            calendar.save_event(text)
        return record("create_event", args, {"id": uid, **args.model_dump(mode="json")})

    # Move the event (same UID) and return it with its new times.
    def move_event(args: MoveEventArgs) -> dict:
        obj, text = stored(args.event_id, moving=True)
        obj.data = ics.moved_ics(text, args.start, args.end)
        with server():
            obj.save()
        title = str(ics.vevents(text)[0].get("summary", ""))
        return record("move_event", args, {"id": args.event_id, "title": title, "untrusted": True,
                                           "start": args.start.isoformat(),
                                           "end": args.end.isoformat()})

    # Delete the event and say which one.
    def cancel_event(args: CancelEventArgs) -> dict:
        obj, _ = stored(args.event_id, moving=False)
        with server():
            obj.delete()
        return record("cancel_event", args, {"cancelled": args.event_id})

    specs = [
        ("get_events", "List calendar events between start and end.", Tier.SAFE,
         GetEventsArgs, get_events),
        ("find_free_slots", "List the free time between start and end.", Tier.SAFE,
         FindFreeSlotsArgs, find_free_slots),
        ("create_event", "Create a calendar event with a title, start and end.",
         Tier.NOTIFY, CreateEventArgs, create_event),
        ("move_event", "Move a calendar event (by its id) to a new start and end.",
         Tier.NOTIFY, MoveEventArgs, move_event),
        ("cancel_event", "Cancel a calendar event by its id.", Tier.CONFIRM,
         CancelEventArgs, cancel_event),
    ]
    reads = {"get_events", "find_free_slots"}  # read-only: offered on a question (M2.3c)
    return [Tool(name=n, description=d, tier=t, args_model=a, fn=f, read_only=n in reads)
            for n, d, t, a, f in specs]
