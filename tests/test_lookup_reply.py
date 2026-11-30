"""Tests for leo/graph/lookup_reply.py: replies for a move looked up by name."""

from leo.graph.lookup_reply import lookup_reply

MON = {"id": "a", "title": "Team standup", "start": "2026-11-30T10:00:00+05:30",
       "end": "2026-11-30T10:30:00+05:30"}
WED = {**MON, "id": "b", "start": "2026-12-02T10:00:00+05:30", "end": "2026-12-02T10:30:00+05:30"}
MOVED = {"id": "d", "title": "Dentist", "start": "2026-12-01T17:00:00+05:30",
         "end": "2026-12-01T18:00:00+05:30"}


# A state where only the calendar agent ran, with these steps and lookup.
def state(steps: list[dict], lookup: dict, language: str = "en", **outcome) -> dict:
    return {"language": language, "agent_results": {"calendar": {
        "steps": steps, "stopped": "done", "lookup": lookup, **outcome}}}


# The lookup entry for these ids.
def lookup(ids: list[str], day=None) -> dict:
    return {"name": "standup", "day": day, "days": 14, "ids": ids}


READ = {"tool": "get_events", "args": {}, "result": [MON, WED]}


def test_several_matches_name_each_with_its_date():
    assert lookup_reply(state([READ], lookup(["a", "b"]))) == (
        "More than one event matches: 'Team standup' (Mon 30 Nov, 10:00-10:30 am) and "
        "'Team standup' (Wed 2 Dec, 10:00-10:30 am). Which one should I move?")
    assert lookup_reply(state([READ], lookup(["a", "b"]), "hinglish")).startswith(
        "Ek se zyada event mile: 'Team standup' (Mon 30 Nov, 10:00-10:30 am) aur ")


def test_no_match_says_not_found_and_nothing_changed():
    none = {"tool": "get_events", "args": {}, "result": []}
    assert lookup_reply(state([none], {**lookup([]), "name": "haircut"})) == (
        "I couldn't find 'haircut' on your calendar in the next 14 days, "
        "so nothing was changed.")
    assert lookup_reply(state([none], {**lookup([], "2026-12-02"), "name": "gym"})) == (
        "I couldn't find 'gym' on your calendar on Wed 2 Dec, so nothing was changed.")
    assert lookup_reply(state([none], {**lookup([]), "name": "haircut"}, "hinglish")) == (
        "Agle 14 din mein aapke calendar mein 'haircut' nahi mila, isliye kuch nahi badla.")


def test_one_match_moved_uses_the_move_reply():
    move = {"tool": "move_event", "args": {}, "result": MOVED}
    steps = [{"tool": "get_events", "args": {}, "result": [MOVED]}, move]
    assert lookup_reply(state(steps, lookup(["d"]))) == (
        "Done! Moved 'Dentist' to Tue 1 Dec, 5:00-6:00 pm.")
    assert lookup_reply(state(steps, lookup(["d"]), assumed_ampm=True)).endswith(
        "Did you mean 5:00 pm?")


def test_other_cases_go_elsewhere():
    failed = [READ, {"tool": "move_event", "args": {}, "result": {"error": "x"}}]
    assert lookup_reply(state(failed, lookup(["a"]))) is None
    assert lookup_reply(state([READ], lookup(["a", "b"]), "hi")) is None
    other = state([READ], lookup(["a", "b"]))
    other["agent_results"]["research"] = {"steps": []}
    assert lookup_reply(other) is None
    assert lookup_reply({"language": "en", "agent_results": {"calendar": {"steps": []}}}) is None
