"""Answering Leo's "when?" questions through the graph (M2.7 follow-up): mock
calendar and tasks, the real reminder tools on a temporary database, a
scripted model, and a clock the test sets. No model call decides any of it."""

from datetime import timedelta

from leo.memory.audit import audit_rows
from leo.memory.store import open_db
from leo.tools.registry import call_tool
from tests.approval_fakes import NOW, pending, say
from tests.test_reminder_agent import WRITES, reminder_graph

WRITES_ALL = WRITES | {"move_reminder"}


# The due times of every reminder not yet fired.
def dues(reminders) -> list[str]:
    return [r["due"] for r in call_tool(reminders, "list_reminders", {})]


# The writes among the calls.
def writes(calls) -> list[tuple]:
    return [c for c in calls if c[0] in WRITES_ALL]


# Every audit row of the test's database.
def audit(tmp_path) -> list[dict]:
    return audit_rows(open_db(tmp_path / "leo.db"))


# P01: a reminder with no time asks when; "Kal 5 baje" sets it for tomorrow 17:00.
def test_when_answered_with_time(tmp_path):
    clock = [NOW]
    graph, log, chat, _reminders = reminder_graph(tmp_path, clock)
    reply, calls, _ = say(graph, log, chat, "Remind me about the dentist.")
    assert not writes(calls) and pending(graph)["kind"] == "remind_when"
    clock[0] = NOW + timedelta(minutes=1)
    reply, calls, llm = say(graph, log, chat, "Kal 5 baje")
    assert [c[0] for c in calls] == ["set_reminder"] and llm == 0
    assert calls[0][1]["due"] == "2026-12-01T17:00:00+05:30"
    assert "dentist" in calls[0][1]["text"] and "Tue 1 Dec, 5:00 pm" in reply
    assert pending(graph)["kind"] == "remind_ampm"  # 5 baje: the pm was assumed
    assert [(r["kind"], r["outcome"]) for r in audit(tmp_path)] == [("remind_when", "approved")]


# P02: another message drops the question with the not-set line; nothing is saved.
def test_when_dropped_by_new_message(tmp_path):
    graph, log, chat, reminders = reminder_graph(tmp_path)
    say(graph, log, chat, "Dentist ka reminder lagao.")
    reply, calls, _ = say(graph, log, chat, "Gym kab hai?")
    assert dues(reminders) == [] and not writes(calls)
    assert "Reminder 'Dentist' set nahi kiya." in reply or "The reminder 'Dentist' was not set." in reply
    assert audit(tmp_path)[-1]["outcome"] == "dropped"


# P03: a time after the 10-minute expiry writes nothing and says it expired.
def test_when_expired(tmp_path):
    clock = [NOW]
    graph, log, chat, reminders = reminder_graph(tmp_path, clock)
    say(graph, log, chat, "Remind me to call mom.")
    clock[0] = NOW + timedelta(minutes=15)
    reply, calls, llm = say(graph, log, chat, "6 pm")
    assert not writes(calls) and llm == 0 and dues(reminders) == []
    assert reply == "That question expired, so the reminder 'call mom' was not set."
    assert audit(tmp_path)[-1]["outcome"] == "expired"


# Exactly 10 minutes old still counts as in time.
def test_when_at_expiry_edge(tmp_path):
    clock = [NOW]
    graph, log, chat, reminders = reminder_graph(tmp_path, clock)
    say(graph, log, chat, "Remind me to call mom.")
    clock[0] = NOW + timedelta(minutes=10)
    say(graph, log, chat, "6 pm")
    assert dues(reminders) == ["2026-11-30T18:00:00+05:30"]


# P09: "haan" to "when?" writes nothing; the reply says it needs a time.
def test_when_yes_without_time(tmp_path):
    graph, log, chat, _reminders = reminder_graph(tmp_path)
    say(graph, log, chat, "Remind me about the dentist.")
    reply, calls, llm = say(graph, log, chat, "haan")
    assert not writes(calls) and llm == 0 and pending(graph) is None
    assert reply == "I need a time for that, so the reminder 'the dentist' was not set."


# "nahi" to "when?" writes nothing and says the reminder was not set.
def test_when_no(tmp_path):
    graph, log, chat, _reminders = reminder_graph(tmp_path)
    say(graph, log, chat, "Remind me about the dentist.")
    reply, calls, _ = say(graph, log, chat, "nahi")
    assert not writes(calls) and reply == "Okay, the reminder 'the dentist' was not set."
    assert audit(tmp_path)[-1]["outcome"] == "rejected"


# A time already past (with a day word) asks when again; the question stays.
def test_when_past_asks_again(tmp_path):
    graph, log, chat, _reminders = reminder_graph(tmp_path)
    say(graph, log, chat, "Remind me about the dentist.")
    reply, calls, _ = say(graph, log, chat, "aaj 8 am")
    assert not writes(calls) and reply.startswith("That time has already passed.")
    assert pending(graph)["kind"] == "remind_when"


# P04: the am/pm question answered with a corrected time moves the one reminder.
def test_ampm_corrected(tmp_path):
    graph, log, chat, reminders = reminder_graph(tmp_path)
    reply, _, _ = say(graph, log, chat, "Check-in ka reminder 1 baje set karo.")
    assert "1:00 pm" in reply and pending(graph)["kind"] == "remind_ampm"
    reply, calls, llm = say(graph, log, chat, "nahi, raat ko 1 baje")
    assert [c[0] for c in calls] == ["list_reminders", "move_reminder"] and llm == 0
    assert dues(reminders) == ["2026-12-01T01:00:00+05:30"]
    assert "Tue 1 Dec, 1:00 am" in reply


# P05: "haan" keeps the reminder as set; no write.
def test_ampm_kept(tmp_path):
    graph, log, chat, reminders = reminder_graph(tmp_path)
    say(graph, log, chat, "Check-in ka reminder 1 baje set karo.")
    reply, calls, _ = say(graph, log, chat, "haan")
    assert not writes(calls) and dues(reminders) == ["2026-11-30T13:00:00+05:30"]
    assert "Mon 30 Nov, 1:00 pm" in reply
    assert audit(tmp_path)[-1]["outcome"] == "approved"


# "nahi" alone to the am/pm question changes nothing and says so.
def test_ampm_no_alone(tmp_path):
    graph, log, chat, reminders = reminder_graph(tmp_path)
    say(graph, log, chat, "Check-in ka reminder 1 baje set karo.")
    reply, calls, _ = say(graph, log, chat, "nahi")
    assert not writes(calls) and dues(reminders) == ["2026-11-30T13:00:00+05:30"]
    assert "nahi badla" in reply or "was not changed" in reply


# A reminder that has already fired is not moved and no new one is made.
def test_ampm_after_fired(tmp_path):
    graph, log, chat, _reminders = reminder_graph(tmp_path)
    say(graph, log, chat, "Check-in ka reminder 1 baje set karo.")
    with open_db(tmp_path / "leo.db") as conn:
        conn.execute("UPDATE reminders SET claimed_at = ?", (NOW.isoformat(),))
        conn.commit()
    reply, calls, _ = say(graph, log, chat, "nahi, raat ko 1 baje")
    assert not writes(calls)
    assert "pehle hi aa chuka" in reply or "already fired" in reply


# The am/pm question dropped by another message keeps the reminder and says so.
def test_ampm_dropped(tmp_path):
    graph, log, chat, reminders = reminder_graph(tmp_path)
    say(graph, log, chat, "Check-in ka reminder 1 baje set karo.")
    reply, calls, _ = say(graph, log, chat, "Gym kab hai?")
    assert dues(reminders) == ["2026-11-30T13:00:00+05:30"] and not writes(calls)
    assert "'check-in' (mon 30 nov, 1:00 pm)" in reply.lower()


# P06: an offer with no clock time asks what time; "7 baje" adds it at 19:00.
def test_offer_time_answered(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    reply, calls, _ = say(graph, log, chat, "Shaam ko meeting hai.")
    assert not writes(calls) and "Mon 30 Nov" in reply and "kis time" in reply.lower()
    assert pending(graph)["kind"] == "offer_time"
    reply, calls, llm = say(graph, log, chat, "7 baje")
    assert [c[0] for c in calls] == ["create_event"] and llm == 0
    assert calls[0][1]["title"] == "Meeting"
    assert calls[0][1]["start"] == "2026-11-30T19:00:00+05:30"
    assert "Mon 30 Nov, 7:00" in reply


# P07: "nahi" to the offer writes nothing.
def test_offer_time_no(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    say(graph, log, chat, "Shaam ko meeting hai.")
    reply, calls, _ = say(graph, log, chat, "nahi")
    assert not writes(calls) and reply == "Theek hai, calendar mein nahi daala."


# "haan" to "what time?" writes nothing: it needs a time.
def test_offer_time_yes_without_time(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    say(graph, log, chat, "Shaam ko meeting hai.")
    reply, calls, _ = say(graph, log, chat, "haan")
    assert not writes(calls) and "time chahiye" in reply


# P08: a bare time with nothing pending is a statement: no write.
def test_bare_time_nothing_pending(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    _reply, calls, _ = say(graph, log, chat, "5 baje")
    assert not writes(calls) and pending(graph) is None
