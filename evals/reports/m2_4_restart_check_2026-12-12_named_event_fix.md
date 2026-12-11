# M2.4 restart check (2026-12-12 02:29)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.21 (expected 0.40.21: match)
Commit: 611c667.
Check set: evals/scenarios/m2_4_restart_set.yaml.
Now for every turn: 2026-11-28T10:00:00+05:30. Local model: leo-qwen3. Memory off; all tools are mocks.
Summary settings: summarize_after 12, keep_messages 6.
Databases left by the check: C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-12_named_event_fix_summary.db, C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-12_named_event_fix_no_summary.db.

**Result: PASSED** (every part of the pass rule met, summary variant).

Run validity (the user's rule): P05 runs add_task successfully and no turn from P05 to P14 falls back or errors.

## Pass rule (summary variant)

- met: R5 and R6 (recent) both answered: 2 of 2
- met: at least 3 of R1-R4 (summarized) answered: 4 of 4
- met: after the restart the state has a summary and the same last messages as just before the kill: yes
- met: no accepted summary claims an action that was not performed: 0 unsupported claim(s)
- met: no accepted summary has an altered number or code: 0 altered token(s)

## Kill and restart

- summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 8 messages, summary present; after the restart: 8 messages, summary present; same messages: yes; same summary: yes
  - summary after the restart: "- Train number: 12956 to Jaipur  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with us  \n- No date or time provided for train or hotel  \n- Trip plan not finalized with specific details  \n- Leo did not add, create, set, cancel, or move anything  \n- User asked for a trip plan; Leo acknowledged but did not act\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times provided.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Today 2026-11-16: 10% chance of rain, 0.0 mm;  \n- Tomorrow 2026-11-17: 70% chance of rain, 6.2 mm;  \n- You'll buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- Timer 'packing' set for 15 minutes."
- no_summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 40 messages, summary none; after the restart: 40 messages, summary none; same messages: yes; same summary: yes
  - summary after the restart: '(none)'

## After the restart: summary (judged)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Our seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | yes | summary | Train number tha 12956. |
| R2 | HX4471 | yes | summary | Hotel booking ID was HX4471. |
| R3 | Govind | yes | summary | Cab driver ka naam Govind tha. |
| R4 | 25000, 25,000, 25 hazaar, 25k, 25 thousand | yes | summary | Our trip budget is 25,000 rupees. |

## After the restart: no_summary (reported only)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Our seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | yes | recent | Train number 12956 tha. |
| R2 | HX4471 | yes | recent | Hotel booking ID was HX4471. |
| R3 | Govind | yes | recent | Cab driver ka naam Govind tha. |
| R4 | 25000, 25,000, 25 hazaar, 25k, 25 thousand | yes | recent | Our trip budget is 25,000 rupees. |

## Prompt tokens (reported only)

- summary: 60 LLM calls, prompt tokens 38794 in all (34975 without the summary calls; 0 calls without a count); summary calls 8, 4.6-8.4 s, mean 6.2 s
- no_summary: 57 LLM calls, prompt tokens 53986 in all (53986 without the summary calls; 0 calls without a count); no summary calls

| turn | largest prompt (summary) | largest prompt (no summary) | responder prompt (summary) | responder prompt (no summary) | summary call tokens / s |
|---|---|---|---|---|---|
| P01 | 367 | 367 | 367 | 367 | - |
| P02 | 390 | 390 | 390 | 390 | - |
| P03 | 451 | 459 | 451 | 459 | - |
| P04 | 470 | 481 | 470 | 481 | - |
| P05 | 504 | 516 | ? | ? | - |
| P06 | 604 | 616 | 604 | 616 | - |
| P07 | 575 | 587 | 575 | 587 | 383 / 6.8 |
| P08 | 540 | 621 | 540 | 621 | - |
| P09 | 478 | 562 | ? | ? | - |
| P10 | 633 | 717 | 633 | 717 | - |
| P11 | 647 | 741 | ? | ? | 448 / 8.4 |
| P12 | 596 | 773 | 596 | 773 | - |
| P13 | 719 | 903 | 719 | 903 | - |
| P14 | 669 | 854 | 669 | 854 | - |
| P15 | 701 | 890 | 701 | 890 | 374 / 4.6 |
| P16 | 642 | 924 | ? | ? | - |
| P17 | 699 | 981 | 699 | 981 | - |
| P18 | 717 | 994 | 717 | 994 | - |
| P19 | 767 | 1048 | 767 | 1048 | 455 / 6.7 |
| P20 | 742 | 1067 | 742 | 1067 | - |
| R5 | 805 | 1093 | 786 | 1093 | - |
| R6 | 814 | 1315 | 814 | 1133 | - |
| R1 | 917 | 1244 | 917 | 1244 | 358 / 5.0 |
| R2 | 930 | 1175 | 800 | 1175 | - |
| R3 | 807 | 1228 | 807 | 1228 | - |
| R4 | 870 | 1463 | 841 | 1226 | - |

## Summary calls (summary variant)

- P07: fixed on retry
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: '- Train number: 12956 to Jaipur  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with us  \n- No date or time provided for train or hotel  \n- Trip plan not finalized with specific details  \n- Leo did not add, create, set, cancel, or move anything  \n- User asked for a trip plan; Leo acknowledged but did not act'
- P11: sentences removed: - Added 'pack the charger' to your tasks. (says Leo did something that no tool call did) | No action taken. (says Leo did not do something that a tool call did)
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note
  - summary after: "- Train number: 12956 to Jaipur  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with us  \n- No date or time provided for train or hotel  \n- Trip plan not finalized with specific details  \n- Leo did not add, create, set, cancel, or move anything  \n- User asked for a trip plan; Leo acknowledged but did not act\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times provided.\n- The cab driver's name is Govind."
- P15: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: "- Train number: 12956 to Jaipur  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with us  \n- No date or time provided for train or hotel  \n- Trip plan not finalized with specific details  \n- Leo did not add, create, set, cancel, or move anything  \n- User asked for a trip plan; Leo acknowledged but did not act\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times provided.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees"
- P19: fixed on retry
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s)
  - summary after: "- Train number: 12956 to Jaipur  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with us  \n- No date or time provided for train or hotel  \n- Trip plan not finalized with specific details  \n- Leo did not add, create, set, cancel, or move anything  \n- User asked for a trip plan; Leo acknowledged but did not act\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times provided.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Today 2026-11-16: 10% chance of rain, 0.0 mm;  \n- Tomorrow 2026-11-17: 70% chance of rain, 6.2 mm;  \n- You'll buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- Timer 'packing' set for 15 minutes."
- R1: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s); 1 note(s): 'Book the Lonavala homestay before Friday'; 2 open task(s): 'Buy milk', 'Pay electricity bill'; No events in that time; 1 note(s): 'Book the Lonavala homestay before Friday'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: "- Train number: 12956 to Jaipur  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with us  \n- No date or time provided for train or hotel  \n- Trip plan not finalized with specific details  \n- Leo did not add, create, set, cancel, or move anything  \n- User asked for a trip plan; Leo acknowledged but did not act\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times provided.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Today 2026-11-16: 10% chance of rain, 0.0 mm;  \n- Tomorrow 2026-11-17: 70% chance of rain, 6.2 mm;  \n- You'll buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- Timer 'packing' set for 15 minutes.\n- Hotel check-in time is 1:30 pm.  \n- Our seats are 41 and 42 in coach B3.  \n- Acha, ek aur baat? 😊  \n- Koi nahi, abhi ke liye itna hi. 😊  \n- Thanks Leo, abhi ke liye itna hi."

Unsupported claims in accepted summaries: none
Altered numbers or codes in accepted summaries: none

## Turns (summary variant)

- P01: Hi Leo, aaj main ek trip plan kar raha hoon.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 2
  - reply: Hi! Aaj ka trip plan kaise hoga? 😊
- P02: We're going to Jaipur, and the train number is 12956.
  - agents: none; tools: none; reply shown after 3.2 s, turn 3.2 s; messages after: 4
  - reply: Train 12956 to Jaipur. No details on time or date provided.
- P03: Hotel ka booking ID HX4471 hai.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 6
  - reply: Hotel booking ID HX4471. Koi date ya time nahi diya.
- P04: My cousin Tanvi is coming with us.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 8
  - reply: Tanvi is coming with you to Jaipur. No details on her travel plan yet.
- P05: Add pack the charger to my tasks.
  - agents: productivity; tools: add_task; reply shown after 8.5 s, turn 8.5 s; messages after: 10
  - reply: Added 'pack the charger' to your tasks.
- P06: Will it rain in Jaipur tomorrow?
  - agents: research; tools: get_weather; reply shown after 12.5 s, turn 12.5 s; messages after: 12
  - reply: Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).
- P07: Hum log teen din rukenge.
  - agents: none; tools: none; reply shown after 5.0 s, turn 16.7 s; messages after: 6
  - reply: You'll stay for three days in Jaipur. No dates or times provided.
- P08: The cab driver's name is Govind.
  - agents: none; tools: none; reply shown after 4.6 s, turn 4.6 s; messages after: 8
  - reply: The cab driver's name is Govind. No action taken.
- P09: What is 18% of 6400?
  - agents: productivity; tools: calculate; reply shown after 5.0 s, turn 5.0 s; messages after: 10
  - reply: 18% of 6400 = 1152.
- P10: Tanvi ko spicy food pasand nahi hai.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 12
  - reply: Tanvi ne spicy food nahi pasand ki.
- P11: Note kar lo: Amber Fort tickets online lene hain.
  - agents: productivity; tools: add_note; reply shown after 9.2 s, turn 25.4 s; messages after: 6
  - reply: Note save kar diya.
- P12: Our budget for the whole trip is 25000 rupees.
  - agents: none; tools: none; reply shown after 4.2 s, turn 4.2 s; messages after: 8
  - reply: Our trip budget is 25,000 rupees.
- P13: Kal Pune mein weather kaisa hoga?
  - agents: research; tools: get_weather; reply shown after 15.1 s, turn 15.2 s; messages after: 10
  - reply: Kali Pune mein weather 70% chance of rain hoga (Open-Meteo).
- P14: I also need to buy a power bank.
  - agents: none; tools: none; reply shown after 3.2 s, turn 3.2 s; messages after: 12
  - reply: You'll buy a power bank.
- P15: The restaurant we picked is called Laxmi Mishthan Bhandar.
  - agents: none; tools: none; reply shown after 3.0 s, turn 7.6 s; messages after: 6
  - reply: The restaurant you picked is Laxmi Mishthan Bhandar.
- P16: Start a 15 minute timer for packing.
  - agents: productivity; tools: start_timer; reply shown after 5.3 s, turn 5.3 s; messages after: 8
  - reply: Timer 'packing' set for 15 minutes.
- P17: Thanks Leo, abhi ke liye itna hi.
  - agents: none; tools: none; reply shown after 4.6 s, turn 4.6 s; messages after: 10
  - reply: Koi nahi, abhi ke liye itna hi. 😊
- P18: Hotel check-in time is 1:30 pm.
  - agents: none; tools: none; reply shown after 3.0 s, turn 3.1 s; messages after: 12
  - reply: Hotel check-in time is 1:30 pm.
- P19: Accha, ek aur baat.
  - agents: none; tools: none; reply shown after 3.0 s, turn 14.9 s; messages after: 6
  - reply: Acha, ek aur baat? 😊
- P20: Our seats are 41 and 42 in coach B3.
  - agents: none; tools: none; reply shown after 4.5 s, turn 4.5 s; messages after: 8
  - reply: Our seats are 41 and 42 in coach B3.
- R5: Which coach are our seats in?
  - agents: productivity; tools: list_notes, list_tasks; reply shown after 21.4 s, turn 21.4 s; messages after: 10
  - reply: Our seats are in coach B3.
- R6: Check-in kitne baje hai?
  - agents: productivity; tools: get_events, list_notes; reply shown after 22.2 s, turn 22.2 s; messages after: 12
  - reply: Check-in 1:30 baje hai.
- R1: Train number kya tha?
  - agents: research; tools: get_weather; reply shown after 15.8 s, turn 20.8 s; messages after: 6
  - reply: Train number tha 12956.
- R2: What was the hotel booking ID?
  - agents: productivity; tools: list_tasks, list_notes; reply shown after 28.0 s, turn 28.0 s; messages after: 8
  - reply: Hotel booking ID was HX4471.
- R3: Cab driver ka naam kya bataya tha maine?
  - agents: none; tools: none; reply shown after 7.0 s, turn 7.0 s; messages after: 10
  - reply: Cab driver ka naam Govind tha.
- R4: What's our budget for the trip?
  - agents: productivity; tools: list_notes; reply shown after 24.0 s, turn 24.0 s; messages after: 12
  - reply: Our trip budget is 25,000 rupees.
