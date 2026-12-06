# Radicale: Leo's local calendar (M2.6)

Leo's calendar lives on this machine in a small CalDAV server, Radicale. It is
free, already in `requirements.txt`, and runs from the project's `.venv`.

- Listens on **127.0.0.1 only** (the Tailscale interface comes in M3.3).
- Login with a user and password (htpasswd file holding only a **sha512 hash**).
- Each user sees only their own calendars; no web admin page.
- All its files (config, users file, events) are in a data folder **outside
  the repository** (`config.yaml` → `calendar.radicale.data_dir`, default
  `D:/LeoData/radicale`). The start script refuses a folder inside the repo.

## One-time setup

1. In `.env` (never committed), set the login Leo and Radicale share:

   ```
   RADICALE_USER=leo
   RADICALE_PASSWORD=<a long random password>
   ```

2. Check `config.yaml`:
   - `calendar.backend: radicale`
   - `calendar.radicale.url: http://127.0.0.1:5232/` (must be 127.0.0.1)
   - `calendar.radicale.data_dir`: a folder outside `D:\Projects\Leo`

## Start it

```powershell
.venv\Scripts\python.exe deploy\radicale\start_radicale.py
```

It writes `config` and `users` into the data folder and runs Radicale in the
foreground until Ctrl+C. Leave it running while you use Leo. (Running it as a
service that starts with Windows is M3.7.)

Leo creates its calendar collection (`calendar.radicale.calendar`, default
`leo`) the first time it connects.

## What Leo does when Radicale is not running

Every calendar request gets: "I can't reach your calendar right now, so I
can't see or change any events." The real reason (refused, timeout, auth) is
logged as a warning by the `leo.calendar` logger. Leo never falls back to the
mock calendar.

## Notes

- Repeating events: Leo reads them (each occurrence in the range) but does not
  move, cancel or clear them yet; it says so and changes nothing.
- All-day events stay all-day; Leo does not move them yet.
- Phone and PC sync (CalDAV clients) comes in M3.6, after Tailscale (M3.3).
- Backups of the data folder come in M3.8.
