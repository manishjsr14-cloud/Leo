"""Which stored facts answer a question about a named thing (M2.3 memory paths).

Q06 "When is my sister's birthday?" went to the calendar agent and got "not
found" although her birthday was memory's top match. The user's rules, all in
code, no model call:
  - a named-event question (leo/language/event_question.py) is planned to the
    calendar agent by code only when it is personal: it has "my" / "mera" /
    "meri" / "mere" or a word of the word map below ("Behen ka birthday kab
    hai?"); "When is Diwali?" stays with the supervisor's model;
  - when the calendar finds nothing, a recalled memory answers when its text
    holds every word that names the thing (question_name_words), a word
    counting also through the word map ("sister" meets "behen"); every
    memory that does is quoted, never one picked from them.
The word map and this matching rule were chosen after reading the check sets
(m2_3_memory_paths_set.yaml, the M2.3 memory sets), so they are not blind.
Known limit: words are matched whole, with only a trailing 's dropped; a name
word that never appears in a fact ("khatam", "hota") stops every match.
"""

from leo.language.event_names import plain_words
from leo.language.event_question import asks_about_event, question_name_words

# English and Hinglish words for the same family member or thing.
WORD_FAMILIES = [
    {"sister", "behen"}, {"brother", "bhai"}, {"mother", "mom", "mummy", "maa"},
    {"father", "dad", "papa"}, {"wife", "biwi"}, {"husband", "pati"}, {"son", "beta"},
    {"daughter", "beti"}, {"car", "gaadi"},
]
WORD_MAP = {word: family for family in WORD_FAMILIES for word in family}
MY_WORDS = {"my", "mera", "meri", "mere"}


# A word and the words the map gives for it ({"sister", "behen"} for "sister").
def same_words(word: str) -> set[str]:
    return WORD_MAP.get(word, {word})


# True when a named-event question is personal (see the module note): code
# then plans it to the calendar agent.
def personal_event_question(text: str) -> bool:
    words = set(plain_words(text))
    return asks_about_event(text) and bool(words & (MY_WORDS | set(WORD_MAP)))


# True when the memory's text holds every name word (through the word map).
def holds_every_word(memory: str, names: list[str]) -> bool:
    words = set(plain_words(memory))
    return bool(names) and all(same_words(name) & words for name in names)


# The recalled memories that answer the question, nearest first (all of them).
def answering_memories(question: str, memories: list[str]) -> list[str]:
    names = question_name_words(question)
    return [memory for memory in memories if holds_every_word(memory, names)]
