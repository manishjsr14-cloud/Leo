"""The code-written reply to a statement that names a coming event (M2.3c fix round a).

After a plain statement no agent runs and nothing is added (M2.3c). When the
statement names an event and a time (leo/language/event_offer.py), the reply
is written here, with no LLM call:
  - the parser read a date: an offer that names the event and shows the date,
    with the time or the part of the day if given, in the user's language
    (prompts/replies.yaml, calendar_offer):
    "'Meeting', Tue 1 Dec, 5:00 pm: should I add this to your calendar?"
  - the parser asks ("kal" with no tense): the parser's question (Hinglish only).
Otherwise None, and the responder's model answers as before.
M2.5: an offer with a clock time is also kept as the pending action
(offer_event, leo/graph/pending.py); the user's yes adds exactly that event:
the title is the event word ("meeting" -> "Meeting"), it starts at the shown
time and lasts calendar.default_event_minutes. Follow-up (the user's rule): the
title also takes the content word right before the event word ("client
meeting" -> "Client meeting"); a content word is one that can name an event
(leo/language/event_names.py: not filler, a day, clock or "do" word) and is
not in NOT_NAME ("Neha ke saath dinner" -> "Dinner", "ek shaadi" -> "Shaadi").
M2.7 follow-up (the user's rules): an offer with no clock time ("Mon 30 Nov,
evening") also asks what time (offer_ask_time) and is kept as an "offer_time"
pending question (offer_question); a time in the next message adds the event
(leo/graph/time_answer.py).
"""

from datetime import datetime, timedelta

from leo.graph.state import LeoState, latest_user_text
from leo.language.event_names import is_name_word
from leo.language.event_offer import EVENT_WORDS, event_time, part_of_day
from leo.language.memory_words import words_of
from leo.language.say_time import say_clock, say_day
from leo.llm.prompts import load_prompt

# Words that pass is_name_word but never name an event (found in the scenario
# messages: "saath meeting", "ek shaadi", "hai flight", "I'm meeting", ...).
NOT_NAME = {"saath", "sath", "ek", "hai", "hain", "tum", "aap", "i'm", "i'll", "which", "koi",
            "bhi", "aur", "and"}


# "Sun 29 Nov", "Sun 29 Nov, 4:00 pm" or "Mon 30 Nov, morning" (part named in `templates`).
def offer_when(text: str, parsed, templates: dict) -> str:
    when = say_day(parsed.date)
    if parsed.time is not None:
        return f"{when}, {say_clock(parsed.time)}"
    part = part_of_day(text)
    return f"{when}, {templates['part_' + part]}" if part else when


# The event's title: the first event word of the message, with the content
# word right before it if there is one, capitalized ("Client meeting", "Meeting").
def offer_title(text: str) -> str:
    words = [word.removesuffix("'s") for word in words_of(text)]
    i = next(i for i, word in enumerate(words) if word in EVENT_WORDS)
    before = words[i - 1] if i > 0 else ""
    if before and is_name_word(before) and before not in NOT_NAME:
        return f"{before} {words[i]}".capitalize()
    return words[i].capitalize()


# The parser's reading of a statement that names a coming event, or None.
def offered(state: LeoState, now: datetime):
    if state.get("turn_kind") != "statement":
        return None
    return event_time(latest_user_text(state), now)


# The offer or the parser's question after a statement, or None.
def offer_reply(state: LeoState, now: datetime) -> str | None:
    parsed = offered(state, now)
    if parsed is None:
        return None
    if parsed.status == "ask":
        return parsed.question
    language = state.get("language")
    if language not in ("en", "hinglish"):
        return None
    text, templates = latest_user_text(state), load_prompt("replies").extra(language)
    offer = templates["calendar_offer"].format(title=offer_title(text),
                                               when=offer_when(text, parsed, templates))
    return offer if parsed.time is not None else offer + templates["offer_ask_time"]


# The event an offer with a clock time would add: {"title", "start", "end"}
# (ISO), or None (no offer, a parser question, no clock time, or Devanagari).
def offer_event(state: LeoState, now: datetime, minutes: int) -> dict | None:
    parsed = offered(state, now)
    if (parsed is None or parsed.status == "ask" or parsed.time is None
            or state.get("language") not in ("en", "hinglish")):
        return None
    start = datetime.combine(parsed.date, parsed.time, now.tzinfo)
    return {"title": offer_title(latest_user_text(state)), "start": start.isoformat(),
            "end": (start + timedelta(minutes=minutes)).isoformat()}


# The "offer_time" question an offer with no clock time leaves: the title, the
# date, the part of the day it named (or None) and the event's length; or None.
def offer_question(state: LeoState, now: datetime, minutes: int) -> dict | None:
    parsed = offered(state, now)
    if (parsed is None or parsed.status == "ask" or parsed.time is not None
            or state.get("language") not in ("en", "hinglish")):
        return None
    text = latest_user_text(state)
    return {"kind": "offer_time", "title": offer_title(text), "date": parsed.date.isoformat(),
            "period": part_of_day(text), "minutes": minutes}
