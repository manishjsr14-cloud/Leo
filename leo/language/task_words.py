"""Words that ask to clear the task list (M2.5).

"Clear my tasks." and "Saare tasks hata do." ask to delete every open task.
Code does it (leo/agents/task_clear.py): every delete waits for the user's
yes. A clear needs the plural "tasks" and a clear or delete word (the calendar's
clear phrases and cancel words: clear my, clear kar do, hata do, hatao,
delete, remove), so "Buy milk is on my tasks" is not one.
"""

from leo.language.calendar_words import asks_to_cancel, asks_to_clear
from leo.language.time_parser import split_words


# True when the message asks to delete every task ("Clear my tasks.").
def asks_to_clear_tasks(text: str) -> bool:
    words = split_words(text)
    return "tasks" in words and ("clear" in words or asks_to_clear(text)
                                 or asks_to_cancel(text))
