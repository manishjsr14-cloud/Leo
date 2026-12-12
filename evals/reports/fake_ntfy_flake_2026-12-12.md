# Fake ntfy flake: test_fake_ntfy_rules (2026-12-12)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22
Python 3.12.10, httpx 0.28.1. Base commit e385af6. Ollama was not used.

## Problem

`tests/test_push_hooks.py::test_fake_ntfy_rules` failed now and then in the
pre-commit hook with `httpx.ReadError: [WinError 10053] An established connection
was aborted by the software in your host machine`: once at the DELETE call
(line 42, server running), once reported after `fake.stop()`.

## Cause

- Not keep-alive: the fake answers with HTTP/1.0 and closes the connection after
  each answer; `httpx.request` opens a fresh connection per call.
- The test sends a body (`content=b"x"`) with every request, the DELETE too.
  `do_DELETE` in `evals/fake_ntfy.py` never read it. A socket closed with unread
  data sends a reset (RST) instead of a normal close; on Windows a reset that
  arrives before the client reads the answer throws the answer away, and the
  client's read fails with WinError 10053. Timing decides, so it is intermittent.
  `do_POST` read its body and never failed.

## Before the fix (scratchpad scripts, raw output)

```
response: http_version=HTTP/1.0 status=200 connection header=None server='BaseHTTP/0.6 Python/3.12.10'
DELETE with body: failed at try 3 of 2000: ReadError: [WinError 10053] An established connection was aborted by the software in your host machine
DELETE without body: 2000 of 2000 ok
POST with body: 2000 of 2000 ok
after stop(), 200 tries: {'ConnectError': 200} (575.6 s)
DELETE with body, 1000 tries: {'ok': 917, 'ReadError: [WinError 10053] An established connection was aborted by the software in your host machine': 83}
```

## Fix

The fake's handler reads the request body (by Content-Length) in every handler
before answering, as real ntfy (Go net/http) does. The test is unchanged.
Leo's push code is unchanged: it opens a fresh client per request, sends no body
with DELETE, and an `httpx.ReadError` is an `httpx.HTTPError`, so `call()` turns it
into `PushFailed("ReadError")` and the sync lists it as failed and retries at the
next sync (new test `tests/test_push.py::test_read_error_is_retried`).

## After the fix

```
DELETE with body, 1000 tries: {'ok': 1000}
DELETE with body: 2000 of 2000 ok
DELETE without body: 2000 of 2000 ok
POST with body: 2000 of 2000 ok
after stop(), 200 tries: {'ConnectError': 200} (574.2 s)
```

test_fake_ntfy_rules as 50 separate pytest runs (stop at first failure),
2026-12-12T23:03:35 to 23:10:38: 50 of 50 passed. The test makes one DELETE per run.

## Open

The failure reported after `fake.stop()` (first incident) was not reproduced:
200 of 200 requests after stop() got ConnectError, before and after the fix.
That incident's output was not kept, so which line failed is not certain; it
may have been the same DELETE reset.
