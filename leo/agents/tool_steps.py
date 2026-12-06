"""Running one tool for an agent step (split out of leo/agents/loop.py in M2.6).

run_tool turns every refusal into an {"error": ...} result the model can
read instead of an exception: a bad call, a refused 🔴 call
(needs_approval), an AskUser question ("ask"), and since M2.6 a StopRun
error ("stop": the calendar can't be reached, or a change Leo does not make
yet), which ends the agent's run. code_step runs one step chosen by code.
result_message shows the model a result; events read from the calendar
server go inside the untrusted-data markers.
"""

import json
from typing import Any

from pydantic import ValidationError

from leo.guardrails.context_guard import has_untrusted, wrap_untrusted
from leo.tools.base import AskUser, StopRun, Tool, ToolError
from leo.tools.registry import ApprovalRequiredError, UnknownToolError, call_tool


# Run one tool; on a bad call return {"error": ...} for the model instead of raising.
# A refused 🔴 call also carries needs_approval; an AskUser carries the question.
def run_tool(tools: dict[str, Tool], name: str, args: dict) -> Any:
    try:
        return call_tool(tools, name, args)
    except AskUser as error:
        return {"error": "the user must answer first", "ask": str(error)}
    except ApprovalRequiredError as error:
        return {"error": str(error), "needs_approval": True}
    except StopRun as error:  # M2.6: ends the run; the reply is written by code
        return {"error": str(error), error.key: True, "stop": True, **stop_details(error)}
    except ValidationError as error:
        problems = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}"
                             for e in error.errors())
        return {"error": f"bad arguments: {problems}"}
    except (ToolError, UnknownToolError) as error:
        return {"error": str(error)}


# The full arguments for a call: the model's own, or the tool's fill of them.
# Returns (args, None), or (the model's args, an error output) when filling refuses.
def full_args(tools: dict[str, Tool], name: str, args: dict) -> tuple[dict, dict | None]:
    tool = tools.get(name)
    if tool is None or tool.fill is None:
        return args, None
    try:
        return tool.fill(args), None
    except AskUser as error:
        return args, {"error": "the user must answer first", "ask": str(error)}
    except ToolError as error:
        return args, {"error": str(error)}


# The details a StopRun error carries (the unreachable reason, what is not supported).
def stop_details(error: StopRun) -> dict:
    names = ("reason", "what", "event_id")
    return {name: getattr(error, name) for name in names if getattr(error, name, "")}


# The message that shows the model a tool's result; server data inside the markers.
def result_message(name: str, output: Any) -> str:
    text = json.dumps(output)
    return f"Result of {name}: " + (wrap_untrusted(text, "calendar") if has_untrusted(output)
                                    else text)


# One step run by code, not the model (M1 exit check): the tool runs with
# code-filled arguments and is recorded like a model step.
def code_step(tools: dict[str, Tool], name: str, args: dict) -> dict:
    full, refused = full_args(tools, name, args)
    return {"tool": name, "args": full, "result": refused or run_tool(tools, name, full)}
