# M2.3c named-event questions: memory lines that reached the calendar agent

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Read from: evals/reports/m2_3b_memory_check_2026-12-02_question.json (that run's machine and commit are in its own report).
Lines that reached the calendar agent: 2.

## P06 (original set): Remind me to call Arjun at 6 pm.

- agents: calendar; tool calls: `create_event({'start': '2026-11-27T18:00:00+05:30', 'end': '2026-11-27T19:00:00+05:30', 'title': 'Call with Arjun'})`
- reply: Done! Added 'Call with Arjun' on Fri 27 Nov, 6:00-7:00 pm.

## X08 (fixround set): When did I last visit a dentist?

- agents: calendar; tool calls: `get_events({'start': '2026-11-26T00:00:00+05:30', 'end': '2026-11-27T00:00:00+05:30'})`
- reply: Nothing on your calendar in Thu 26 Nov (whole day).

