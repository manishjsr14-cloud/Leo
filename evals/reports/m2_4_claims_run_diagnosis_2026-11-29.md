# Diagnosis of the degraded claim-check run (2026-11-29)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); the run of `m2_4_restart_check_claims_2026-11-29.md` (commit d7a6237).
Sources: that report's JSON (per-call provider, fallback reason, times), the run's stderr (gateway warnings), the Ollama server log (`%LOCALAPPDATA%\Ollama\server.log`), and one replay of the P05 agent request sent to Groq (scratch script, not committed). No code was changed for this note.

## Why the local model reported model_loading for P05-P12

- Ollama updated itself just before the run: `upgrade.log` ends at 15:02:51, and the server restarted at 15:02:53 as "version 0.40.19". The run's first request reached it at 15:15.
- P05's supervisor call ran locally (first token 5.2 s, 5.7 s in all). The productivity agent call that followed (518 tokens, 515 of them from the prompt cache) got to "init sampler" in llama-server, and then nothing more was logged until it was cancelled: `[GIN] 15:16:03 | 500 | 20.01s`. There is no "prompt eval" or "eval" timing line for that task, and no model load or unload anywhere near it. So **the model was loaded; this one request stalled**, and the log doesn't say why.
- The 20 s first-token limit fired (`falling back to groq: reason=first_token_timeout`), and the gateway started its one background load, as the M2.3 fix intends. That load ended with `background model load finished in 6.0 s` (the warm-up request itself computed 1 token in 27.6 ms; the rest was waiting).
- P05's Groq fallback took about 2.5 s. P06-P11 were then short Groq calls (0.5-1.3 s per turn, about 5 s in all), which fall inside those 6 s, so each of them was labelled `model_loading`. P12's responder was the last one; its summary call already ran locally, and every call from P13 on was local.
- **The background-load fix behaved as designed:** one load started, it did not stop the next turns, and local calls came back once it ended. But the label `model_loading` is misleading here: what triggered it was a stalled request on a model that was already loaded, not a cold load. This was a single occurrence, and the cause of the stall is not known (it was the first run after the Ollama update; the 11-28 run on the older version ran P05 locally).

## Why Groq returned api_error

- All three failed turns (P05, P06, P11) failed on an **agent** call sent to Groq. Every Groq supervisor, responder and summary call in the run succeeded.
- Replaying the P05 productivity-agent request to Groq gave `BadRequestError` 400: `json schema name must match the pattern ^[a-zA-Z0-9_-]+$` (param `response_format`).
- `leo/llm/clients.py` `json_schema_format` sends `output_model.__name__` as the schema name. For agent steps that is `RootModel[Union[Call_add_task, Call_list_tasks, ..., Done]]` (from `leo/agents/step_schema.py` `step_model`), and the brackets, commas and spaces break Groq's rule.
- So it was not a rate limit and not the key: **every agent call that falls back to Groq fails**, every time. This bug is not part of the summary change, and it has not been fixed.
