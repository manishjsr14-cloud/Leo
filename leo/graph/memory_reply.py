"""The reply to an explicit memory request, written by code (M2.3 memory paths).

"Yaad rakhna, ..." / "Remember that ..." is stored by memory_recall before the
supervisor and the reply (leo/graph/memory_nodes.py). The reply then says what
was stored, in the user's own words, or that it could not be saved; it never
claims a save that failed. English for an English message, else the Hinglish
(Roman) wording.
"""

from leo.graph.state import LeoState
from leo.llm.prompts import load_prompt


# The confirmation, or None when this message was not an explicit memory request.
def memory_reply(state: LeoState) -> str | None:
    remembered = state.get("remembered")
    if not remembered:
        return None
    language = "en" if state.get("language") == "en" else "hinglish"
    templates = load_prompt("replies").extra(language)
    if remembered["saved"]:
        return templates["remembered"].format(fact=remembered["fact"])
    return templates["remember_failed"]
