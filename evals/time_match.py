"""Time scoring v2 (M2.7): a time in a reply counts only for the item it is named with.

The M2.6 scorer matched exact text anywhere in the reply, so "4:00-5:00 pm"
missed "4:00 pm" and a Meeting could take its time from the Dentist's range
(docs/known_limits.md, R08). Here:
  - clock_times reads every clock time written in a piece of text: "1 pm",
    "1:00 pm", "13:00", "8 am", "1 baje" (both 1:00 and 13:00, as it is
    ambiguous); a range such as "4:00-5:00 pm" gives only its start, with the
    end's am/pm;
  - item_segment is the text from an item's name up to the next item's name;
  - item_has_time is True when the item's segment names the expected time.
Times are minutes after midnight. Used by the M2.7 scorer, and beside the
unchanged M2.6 scorer for information only (evals/time_match_m2_6.py).
"""

import re

TIME = re.compile(
    r"(?<![\d:])(\d{1,2})(?::(\d{2}))?(?:\s*(am|pm|a\.m\.|p\.m\.|baje)\b)?"
    r"(\s*(?:-|–|to)\s*(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)?)?",
    re.IGNORECASE)


# Minutes after midnight for an hour, minute and am/pm word ("" = 24-hour clock).
def minutes(hour: int, minute: int, half: str) -> list[int]:
    half = half.lower().replace(".", "")
    if half == "baje":
        return sorted({(hour % 12) * 60 + minute, (hour % 12 + 12) * 60 + minute})
    if half in ("am", "pm"):
        return [(hour % 12 + (12 if half == "pm" else 0)) * 60 + minute]
    return [hour * 60 + minute]


# Every clock time written in `text`, each as a list of possible minute values.
# A bare number with no ":" and no am/pm/baje is not a time ("2 reminders").
def clock_times(text: str) -> list[list[int]]:
    found = []
    for m in TIME.finditer(text):
        hour, minute, half = int(m.group(1)), m.group(2), m.group(3) or ""
        if m.group(4) and not half:
            half = m.group(7) or ""  # "4:00-5:00 pm": the start takes the end's pm
        if minute is None and not half:
            continue
        if hour > 23 or (minute and int(minute) > 59):
            continue
        found.append(minutes(hour, int(minute or 0), half))
    return found


# "HH:MM" -> minutes after midnight.
def hhmm(value: str) -> int:
    hour, minute = value.split(":")
    return int(hour) * 60 + int(minute)


# The text from the first `name` (case ignored) up to the first other name
# after it, or the end; None when the name is not in the text.
def item_segment(text: str, name: str, names: list[str]) -> str | None:
    lower = text.lower()
    start = lower.find(name.lower())
    if start < 0:
        return None
    after = start + len(name)
    ends = [lower.find(other.lower(), after) for other in names if other.lower() != name.lower()]
    ends = [e for e in ends if e >= 0]
    return text[start:min(ends) if ends else len(text)]


# True when the item `name` is in the text and a time written with it is `time` ("HH:MM").
def item_has_time(text: str, name: str, names: list[str], time: str) -> bool:
    segment = item_segment(text, name, names)
    if segment is None:
        return False
    return any(hhmm(time) in options for options in clock_times(segment))
