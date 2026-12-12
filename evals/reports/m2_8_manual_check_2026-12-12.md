# M2.8 manual check: phone push on both phones (2026-12-12)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (read when this report was written, after the check)
Commit: b61a5ca (Leo started from the main tree on this commit).
Check set: evals/scenarios/m2_8_push_set.yaml, manual check (the user's).
Done by: the user; recorded by Claude from the user's message. No times were measured by Claude.

**Result: MET** (the user's report).

## Setup

- ntfy app on the iPhone and on the Samsung Android phone, both subscribed to the topic from `.env` (`NTFY_TOPIC`, not written here) on ntfy.sh.
- Privacy setting: full (config.yaml `push.privacy`).
- Steps given to the user: start `python -m leo.cli` (expected line "Phone push: on (ntfy, privacy full)."), set "Remind me to stretch in 5 minutes.", wait about 30 s, close the laptop lid, check both phones at the reminder time, then watch about 2 more minutes for a second notification.

## The user's result, word for word

> Arrived on both phone on time and no sceond reminder on both

## Not recorded

- The exact arrival times, the notification title and text, and the "Phone push: on" line were not reported back, so they are not quoted here.
