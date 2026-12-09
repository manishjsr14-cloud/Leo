"""Words that ask for a reminder or a timer, and the reminder's text (M2.7).

Code decides (the user's rules): a message with a reminder word (remind,
reminder(s), yaad dila...) is a reminder request or question, never a timer;
a message with "timer" and no reminder word is a timer. "Mujhe yaad hai"
(I remember) is not a reminder word.
reminder_text takes the reminder's text from the message, with the time
words taken out first: "remind me to/about/that/of X", "yaad dila... ki X",
"X ka/ki/ke reminder", "reminder for/to/about X". None when none of these
fits; the reply then asks what to remind about. These rules were written
after reading the M2.7 check set, so the set does not test them blind.
"""

import re

REMIND = re.compile(r"\b(remind\w*|yaad\s+dila\w*)\b", re.IGNORECASE)
TIMER = re.compile(r"\btimers?\b", re.IGNORECASE)

# Time words taken out before the text is read (durations, clock times, days).
DAYS = ("monday|tuesday|wednesday|thursday|friday|saturday|sunday|somvar|mangalvar|budhvar"
        "|guruvar|shukravar|shanivar|ravivar")
TIME_WORDS = [
    r"\b(?:in|after)\s+\d+(?:\.\d+)?\s*(?:minutes?|mins?|hours?|hrs?)\b",
    r"\b\d+(?:\.\d+)?\s*(?:minutes?|mins?|ghante|ghanta|hours?)\s*(?:mein|me|baad|later)\b",
    r"\b(?:at\s+|by\s+)?\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m\.|p\.m\.|baje)(?!\w)",
    r"\bat\s+\d{1,2}(?::\d{2})?\b",
    (r"\b(?:today|tomorrow|tonight|day after tomorrow|aaj|kal|parso|subah|shaam|sham|raat"
     r"|dopahar|morning|afternoon|evening|night)\b"),
    rf"\b(?:on\s+|next\s+)?(?:{DAYS})\b",
]
TEXT_RULES = [
    re.compile(r"\bremind\s+me\s+(?:to|about|that|of)\s+(.+)", re.IGNORECASE),
    re.compile(r"\byaad\s+dila\w*\s+(?:ki|ke|that)\s+(.+)", re.IGNORECASE),
    re.compile(r"^(.+?)\s+(?:ka|ki|ke)\s+reminder\b", re.IGNORECASE),
    re.compile(r"\breminder\s+(?:for|to|about)\s+(.+)", re.IGNORECASE),
]
TRAILING = re.compile(r"[\s,.!?]*(?:\b(?:please|plz|set\s+karo|set\s+kar\s+do|lagao|"
                      r"laga\s+do)\b)?[\s,.!?]*$", re.IGNORECASE)


# True when the message asks about or for a reminder (remind, reminder, yaad dila...).
def asks_reminder(text: str) -> bool:
    return bool(REMIND.search(text))


# True when the message is about a timer and has no reminder word.
def asks_timer(text: str) -> bool:
    return bool(TIMER.search(text)) and not asks_reminder(text)


# The message with its time words taken out and spaces tidied.
def without_time_words(text: str) -> str:
    for pattern in TIME_WORDS:
        text = re.sub(pattern, " ", text, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", text).strip()


# The reminder's text ("call the plumber"), or None when no rule fits.
def reminder_text(text: str) -> str | None:
    plain = without_time_words(text)
    for rule in TEXT_RULES:
        found = rule.search(plain)
        if found:
            words = TRAILING.sub("", found.group(1)).strip(" ,.!?")
            if words and not REMIND.fullmatch(words):
                return words
    return None
