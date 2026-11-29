# Diagnosis of the failed Groq smoke calls S2 and S3 (2026-11-29)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19 (the smoke run's line; the replay ran straight after it on the same commit, b6b4742).
Source: one replay of S2 and S3 to Groq (scratch script, not committed): the raw reply and the Pydantic error. The gateway does not keep a Groq reply that fails the schema, so the smoke report shows no text for them. No code was changed for this note.

## What Groq returned

- S2 (calendar, first step): `{"create_event": {"title": "Meeting with Ravi", "start": "2026-11-30T16:00:00", "end": "2026-11-30T17:00:00"}}`. Rejected: "Input should have timezone info" for start and end. The JSON schema only says `format: date-time`; Groq does not enforce a time zone (no strict mode), and Leo's Pydantic model needs one.
- S3 (calendar, later step): `{"create_event": {"title": "Meeting with Ravi"}}`. Rejected: start and end missing.

## Why

- The smoke builds the calendar steps from the raw mock calendar tools. The real calendar agent never sends those: it first reads the times from the message and fills start and end by code (`fill_calendar_tools`), so the model is asked only for the title, which is what the prompt's example shows. S3's reply follows that example. So S3, and partly S2, fail because the smoke's calendar requests do not match the agent's real requests (a flaw in the smoke, written by Claude), not only because of Groq.
- S2 still shows a real difference: Groq can write times without a time zone where the schema allows it, and the local model's replies are not checked here.
- Neither call failed with api_error: the schema names `AgentFirstStep` and `AgentStep` were accepted.

## The suite's K04

K04's calendar step also ended in bad_output on Groq. Its text was not kept, so the cause is not known. On Groq-only calls one bad reply raises at once: the gateway's second try and the agent loop's argument-error path (`loose_call`) run only for local replies.
