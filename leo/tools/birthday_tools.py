"""Names, descriptions and tiers of the 4 birthday tools (M2.9, section 9).

save_birthday 🟡 (contact, one Leo-marked yearly series and its reminders),
list_birthdays 🟢 and read-only (also the one read a birthday statement may
run, called by code), change_birthday 🔴 and delete_birthday 🔴: they run
only after the user's yes (leo/graph/approval.py). Only code calls them
(leo/agents/birthday_request.py); no model is offered them.
The real and mock versions use this one list, so they can never drift apart.
"""

from leo.tools.base import Tier, Tool
from leo.tools.birthday_args import (
    ChangeBirthdayArgs,
    DeleteBirthdayArgs,
    ListBirthdaysArgs,
    SaveBirthdayArgs,
)

# name -> (description, argument schema, tier)
SPECS = {
    "save_birthday": ("Save a birthday: contact, yearly event and reminders.",
                      SaveBirthdayArgs, Tier.NOTIFY),
    "list_birthdays": ("List the saved birthdays, soonest first.", ListBirthdaysArgs,
                       Tier.SAFE),
    "change_birthday": ("Change a saved birthday's date (only after the user's yes).",
                        ChangeBirthdayArgs, Tier.CONFIRM),
    "delete_birthday": ("Remove a birthday with its event, contact and reminders.",
                        DeleteBirthdayArgs, Tier.CONFIRM),
}


# Turn a name -> function dict into the 4 Tool objects.
def make_tools(functions: dict) -> list[Tool]:
    if set(functions) != set(SPECS):
        raise ValueError(f"functions must be exactly {sorted(SPECS)}")
    return [Tool(name=name, description=description, args_model=args_model, tier=tier,
                 fn=functions[name], read_only=name == "list_birthdays")
            for name, (description, args_model, tier) in SPECS.items()]
