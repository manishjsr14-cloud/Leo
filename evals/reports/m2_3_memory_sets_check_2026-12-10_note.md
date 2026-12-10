# Note on m2_3_memory_sets_check_2026-12-10 (written after the run)

The report is kept as it ran. One figure in it is not a measurement:

- "Embedder load: 12341.5 s" is not a load time. The run started at 18:23
  (log file created 18:23:20). Windows' System log shows the laptop entering
  Modern Standby at 18:24:18 (reason: Lid), a power source change at 18:24:29,
  hibernation at 21:45:06 ("Standby Battery Budget Exceeded"), and the system
  leaving standby at 21:48:49 (reason: Lid), with another power source change at
  21:48:48. The embedder's weight loading itself took about 5 s in the run's
  log; the rest of the 12341.5 s is time spent asleep.
- The header's power state ("plugged in (battery 96 %)") was read at 18:23,
  before the power source changes, so it may not describe the whole run.
- Every turn ran after the wake (the report was written at 22:04; the turns add
  up to 901.3 s). The memory results, LLM call counts and turn times come from
  that period. Whether the laptop was on mains power during the turns was not
  recorded.

Not rerun (the user decides). From the next run on, the laptop should stay
awake with the lid open for the whole run.
