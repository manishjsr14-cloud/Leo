"""Phone push through ntfy (M2.8, architecture section 9.1): the ntfy client and the push's words.

A reminder's push is a delayed ntfy message: POST /<topic>/<sequence id> with
an "At" header (the delivery time as a Unix timestamp). ntfy's documented
rules (docs.ntfy.sh/publish, server v2.16.0 and later): a publish with the
same sequence id replaces a scheduled message that has not been delivered; a
DELETE of /<topic>/<sequence id> cancels it, so it is never delivered; a delay
must be between 10 seconds and 3 days.
The message format is kept stable for the watch (Phase 16.2): title "Leo
reminder", tag "leo-reminder", and the sequence id
"leo-reminder-<reminder id>-<created yyyymmddThhmmss>". The text is the
reminder's text under the "full" privacy setting, or only "Leo reminder,
6:00 pm" under "generic" (no reminder words leave the laptop).
The topic works as a password: it must be long and random, and it is never
written to a log (errors name only their kind, never the URL).
"""

import logging
import re
from collections.abc import Callable
from datetime import datetime
from typing import NamedTuple

import httpx

from leo.language.say_time import say_clock
from leo.tools.reminder_tools import ZONE

log = logging.getLogger("leo.reminders")

TITLE = "Leo reminder"
TAG = "leo-reminder"
TOPIC_RULE = re.compile(r"[A-Za-z0-9_-]{32,64}")


class PushFailed(Exception):
    """ntfy could not be reached or refused the request; the message names only the kind."""


class Ntfy(NamedTuple):
    """The two ntfy calls Leo makes: publish a delayed message, and cancel one."""

    publish: Callable[[str, datetime, str, str], None]  # (sequence id, deliver at, title, text)
    cancel: Callable[[str], None]  # (sequence id)


# Why a topic can't be used ("" when it can): it must be 32-64 letters, digits, - or _.
def topic_problem(topic: str) -> str:
    if not topic:
        return "NTFY_TOPIC is not set in .env"
    if not TOPIC_RULE.fullmatch(topic):
        return "NTFY_TOPIC must be 32-64 letters, digits, - or _ (long and random)"
    return ""


# The reminder's stable sequence id: its id and its creation time.
def sequence_id(reminder: dict) -> str:
    created = datetime.fromisoformat(reminder["created"]).astimezone(ZONE)
    return f"{TAG}-{reminder['id']}-{created:%Y%m%dT%H%M%S}"


# The reminder id a sequence id carries, or None when it is not Leo's.
def reminder_id_of(sequence: str) -> int | None:
    found = re.fullmatch(rf"{TAG}-(\d+)-\d{{8}}T\d{{6}}", sequence)
    return int(found.group(1)) if found else None


# The push's title and text: the reminder text ("full"), or only its time ("generic").
def push_words(reminder: dict, privacy: str) -> tuple[str, str]:
    if privacy == "generic":
        due = datetime.fromisoformat(reminder["due"]).astimezone(ZONE)
        return TITLE, f"{TITLE}, {say_clock(due)}"
    return TITLE, reminder["text"]


# Send one request; tests wrap this function so nothing reaches a real server.
def send_request(method: str, url: str, timeout: float, **kwargs) -> httpx.Response:
    with httpx.Client(timeout=timeout) as client:
        return client.request(method, url, **kwargs)


# An ntfy client for `topic` on the server at `url`; `token` only if the server needs a login.
def ntfy_client(url: str, topic: str, token: str, timeout: float) -> Ntfy:
    base = f"{url.rstrip('/')}/{topic}"
    login = {"Authorization": f"Bearer {token}"} if token else {}

    # One request to /<topic>/<sequence id>; any failure becomes PushFailed (no URL in it).
    def call(method: str, sequence: str, ok_missing: bool = False, **kwargs) -> None:
        try:
            response = send_request(method, f"{base}/{sequence}", timeout, **kwargs)
        except httpx.HTTPError as error:
            raise PushFailed(type(error).__name__) from None
        if response.status_code == 404 and ok_missing:
            return
        if response.status_code >= 400:
            raise PushFailed(f"HTTP {response.status_code}")

    # Hand ntfy a message to deliver at `deliver` (replaces one with the same sequence id).
    def publish(sequence: str, deliver: datetime, title: str, text: str) -> None:
        headers = {**login, "At": str(int(deliver.timestamp())), "Title": title, "Tags": TAG}
        call("POST", sequence, headers=headers, content=text.encode("utf-8"))

    # Cancel the delayed message (nothing to cancel counts as done).
    def cancel(sequence: str) -> None:
        call("DELETE", sequence, ok_missing=True, headers=login)

    return Ntfy(publish=publish, cancel=cancel)
