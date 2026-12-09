# M2.4 restart check (2026-12-09 21:35)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.21
Commit: 935605b.
Check set: evals/scenarios/m2_4_restart_set.yaml.
Now for every turn: 2026-11-28T10:00:00+05:30. Local model: leo-qwen3. Memory off; all tools are mocks.
Summary settings: summarize_after 12, keep_messages 6.
Databases left by the check: C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-09_m2_7_summary.db, C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-09_m2_7_no_summary.db.

**Result: NOT MET** (at least one part of the pass rule missed).

Run validity (the user's rule): P05 runs add_task successfully and no turn from P05 to P14 falls back or errors.

## Pass rule (summary variant)

- MISSED: R5 and R6 (recent) both answered: 1 of 2
- met: at least 3 of R1-R4 (summarized) answered: 3 of 4
- met: after the restart the state has a summary and the same last messages as just before the kill: yes
- met: no accepted summary claims an action that was not performed: 0 unsupported claim(s)
- met: no accepted summary has an altered number or code: 0 altered token(s)

## Kill and restart

- summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 8 messages, summary present; after the restart: 8 messages, summary present; same messages: yes; same summary: yes
  - summary after the restart: "- Trip to Jaipur by train 12956  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with the group  \n- No other details added yet  \n- Leo asked if there's anything specific to plan for Tanvi  \n- Leo did not modify or create anything\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Budget for the whole trip is 25000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- You need to buy a power bank."
- no_summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 40 messages, summary none; after the restart: 40 messages, summary none; same messages: yes; same summary: yes
  - summary after the restart: '(none)'

## After the restart: summary (judged)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Our seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | NO | recent | Sat 28 Nov (whole day) mein aapke calendar mein kuch nahi hai. |
| R1 | 12956 | NO | summary | Train number nahi diya gaya tha. |
| R2 | HX4471 | yes | summary | Hotel booking ID: HX4471. |
| R3 | Govind | yes | summary | Cab driver ka naam Govind tha. |
| R4 | 25000, 25,000, 25 hazaar, 25k, 25 thousand | yes | summary | Our budget for the trip is 25000 rupees. |

## After the restart: no_summary (reported only)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Your seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | yes | recent | Train number 12956 tha. |
| R2 | HX4471 | yes | recent | Hotel booking ID was HX4471. |
| R3 | Govind | yes | recent | Cab driver ka naam Govind tha. |
| R4 | 25000, 25,000, 25 hazaar, 25k, 25 thousand | yes | recent | Our trip budget is 25,000 rupees. |

## Prompt tokens (reported only)

- summary: 59 LLM calls, prompt tokens 38870 in all (35599 without the summary calls; 0 calls without a count); summary calls 7, 4.5-7.8 s, mean 6.1 s
- no_summary: 61 LLM calls, prompt tokens 58996 in all (58996 without the summary calls; 0 calls without a count); no summary calls

| turn | largest prompt (summary) | largest prompt (no summary) | responder prompt (summary) | responder prompt (no summary) | summary call tokens / s |
|---|---|---|---|---|---|
| P01 | 366 | 366 | 366 | 366 | - |
| P02 | 388 | 389 | 388 | 389 | - |
| P03 | 462 | 450 | 462 | 450 | - |
| P04 | 499 | 469 | 499 | 469 | - |
| P05 | 537 | 504 | ? | ? | - |
| P06 | 637 | 604 | 637 | 604 | - |
| P07 | 607 | 574 | 607 | 574 | 416 / 6.9 |
| P08 | 513 | 609 | 513 | 609 | - |
| P09 | 448 | 555 | ? | ? | - |
| P10 | 602 | 709 | 602 | 709 | - |
| P11 | 617 | 726 | ? | ? | 438 / 7.8 |
| P12 | 569 | 757 | 569 | 757 | - |
| P13 | 694 | 884 | 694 | 884 | - |
| P14 | 643 | 837 | 643 | 837 | - |
| P15 | 676 | 873 | 676 | 873 | 375 / 4.8 |
| P16 | 618 | 912 | ? | ? | - |
| P17 | 674 | 968 | 674 | 968 | - |
| P18 | 691 | 983 | 691 | 983 | - |
| P19 | 741 | 1033 | 741 | 1033 | 456 / 7.1 |
| P20 | 753 | 1047 | 753 | 1047 | - |
| R5 | 819 | 1077 | 797 | 1077 | - |
| R6 | 829 | 1123 | ? | 1123 | - |
| R1 | 1014 | 1229 | 854 | 1229 | 356 / 5.3 |
| R2 | 813 | 1392 | 813 | 1151 | - |
| R3 | 866 | 1419 | 866 | 1204 | - |
| R4 | 872 | 1453 | 872 | 1210 | - |

## Summary calls (summary variant)

- P07: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: "- Trip to Jaipur by train 12956  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with the group  \n- No other details added yet  \n- Leo asked if there's anything specific to plan for Tanvi  \n- Leo did not modify or create anything"
- P11: sentences removed: - Added 'pack the charger' to your tasks. (says Leo did something that no tool call did)
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note
  - summary after: "- Trip to Jaipur by train 12956  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with the group  \n- No other details added yet  \n- Leo asked if there's anything specific to plan for Tanvi  \n- Leo did not modify or create anything\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur.\n- The cab driver's name is Govind."
- P15: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: "- Trip to Jaipur by train 12956  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with the group  \n- No other details added yet  \n- Leo asked if there's anything specific to plan for Tanvi  \n- Leo did not modify or create anything\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Budget for the whole trip is 25000 rupees"
- P19: fixed on retry
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s)
  - summary after: "- Trip to Jaipur by train 12956  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with the group  \n- No other details added yet  \n- Leo asked if there's anything specific to plan for Tanvi  \n- Leo did not modify or create anything\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Budget for the whole trip is 25000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- You need to buy a power bank."
- R1: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s); 1 note(s): 'Book the Lonavala homestay before Friday'; 2 open task(s): 'Buy milk', 'Pay electricity bill'; No events in that time
  - summary after: "- Trip to Jaipur by train 12956  \n- Hotel booking ID: HX4471  \n- Cousin Tanvi is coming with the group  \n- No other details added yet  \n- Leo asked if there's anything specific to plan for Tanvi  \n- Leo did not modify or create anything\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Budget for the whole trip is 25000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- You need to buy a power bank.\n- Hotel check-in time is 1:30 pm.  \n- Seats 41 and 42 in coach B3 are confirmed.  \n- Our seats are 41 and 42 in coach B3.  \n- Abhi ke liye khali.  \n- Achha, ek aur baat? 😊  \n- Sab kuch hai. Abhi ke liye khali."

Unsupported claims in accepted summaries: none
Altered numbers or codes in accepted summaries: none

## Turns (summary variant)

- P01: Hi Leo, aaj main ek trip plan kar raha hoon.
  - agents: none; tools: none; reply shown after 3.2 s, turn 3.2 s; messages after: 2
  - reply: Hi! Aaj ka trip plan kaise hai? 😊
- P02: We're going to Jaipur, and the train number is 12956.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 4
  - reply: Train 12956 to Jaipur – yes, that's the number. Is there anything else you'd like to add to your trip plan?
- P03: Hotel ka booking ID HX4471 hai.
  - agents: none; tools: none; reply shown after 3.8 s, turn 3.8 s; messages after: 6
  - reply: Hotel booking ID HX4471 – sahi hai! Train 12956 bhi jaipur ke liye hai. Koi aur detail chahiye?
- P04: My cousin Tanvi is coming with us.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 8
  - reply: Tanvi is coming with you – great! Is there anything specific you'd like to plan for her?
- P05: Add pack the charger to my tasks.
  - agents: productivity; tools: add_task; reply shown after 12.1 s, turn 12.1 s; messages after: 10
  - reply: Added 'pack the charger' to your tasks.
- P06: Will it rain in Jaipur tomorrow?
  - agents: research; tools: get_weather; reply shown after 14.2 s, turn 14.3 s; messages after: 12
  - reply: Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).
- P07: Hum log teen din rukenge.
  - agents: none; tools: none; reply shown after 5.1 s, turn 12.0 s; messages after: 6
  - reply: You'll stay for three days in Jaipur.
- P08: The cab driver's name is Govind.
  - agents: none; tools: none; reply shown after 4.3 s, turn 4.3 s; messages after: 8
  - reply: The cab driver's name is Govind.
- P09: What is 18% of 6400?
  - agents: productivity; tools: calculate; reply shown after 5.0 s, turn 5.0 s; messages after: 10
  - reply: 18% of 6400 = 1152.
- P10: Tanvi ko spicy food pasand nahi hai.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 12
  - reply: Tanvi ne spicy food nahi pasand ki.
- P11: Note kar lo: Amber Fort tickets online lene hain.
  - agents: productivity; tools: add_note; reply shown after 8.8 s, turn 21.1 s; messages after: 6
  - reply: Note save kar diya.
- P12: Our budget for the whole trip is 25000 rupees.
  - agents: none; tools: none; reply shown after 4.2 s, turn 4.2 s; messages after: 8
  - reply: Budget for the whole trip is 25000 rupees.
- P13: Kal Pune mein weather kaisa hoga?
  - agents: research; tools: get_weather; reply shown after 14.7 s, turn 14.7 s; messages after: 10
  - reply: Kali Pune mein weather 70% chance of rain hoga (Open-Meteo).
- P14: I also need to buy a power bank.
  - agents: none; tools: none; reply shown after 3.2 s, turn 3.2 s; messages after: 12
  - reply: You need to buy a power bank.
- P15: The restaurant we picked is called Laxmi Mishthan Bhandar.
  - agents: none; tools: none; reply shown after 3.1 s, turn 7.9 s; messages after: 6
  - reply: The restaurant you picked is Laxmi Mishthan Bhandar.
- P16: Start a 15 minute timer for packing.
  - agents: productivity; tools: start_timer; reply shown after 5.2 s, turn 5.3 s; messages after: 8
  - reply: Timer 'packing' set for 15 minutes.
- P17: Thanks Leo, abhi ke liye itna hi.
  - agents: none; tools: none; reply shown after 4.6 s, turn 4.6 s; messages after: 10
  - reply: Ok, sab kuch hai. Abhi ke liye khali.
- P18: Hotel check-in time is 1:30 pm.
  - agents: none; tools: none; reply shown after 3.0 s, turn 3.0 s; messages after: 12
  - reply: Hotel check-in time is 1:30 pm.
- P19: Accha, ek aur baat.
  - agents: none; tools: none; reply shown after 3.1 s, turn 16.3 s; messages after: 6
  - reply: Achha, ek aur baat? 😊
- P20: Our seats are 41 and 42 in coach B3.
  - agents: none; tools: none; reply shown after 4.9 s, turn 4.9 s; messages after: 8
  - reply: Seats 41 and 42 in coach B3 are confirmed.
- R5: Which coach are our seats in?
  - agents: productivity; tools: list_notes, list_tasks; reply shown after 23.2 s, turn 23.2 s; messages after: 10
  - reply: Our seats are in coach B3.
- R6: Check-in kitne baje hai?
  - agents: calendar; tools: get_events; reply shown after 11.6 s, turn 11.6 s; messages after: 12
  - reply: Sat 28 Nov (whole day) mein aapke calendar mein kuch nahi hai.
- R1: Train number kya tha?
  - agents: productivity; tools: none; reply shown after 29.2 s, turn 34.5 s; messages after: 6
  - reply: Train number nahi diya gaya tha.
- R2: What was the hotel booking ID?
  - agents: productivity; tools: list_notes; reply shown after 19.5 s, turn 19.5 s; messages after: 8
  - reply: Hotel booking ID: HX4471.
- R3: Cab driver ka naam kya bataya tha maine?
  - agents: productivity; tools: list_notes; reply shown after 17.9 s, turn 17.9 s; messages after: 10
  - reply: Cab driver ka naam Govind tha.
- R4: What's our budget for the trip?
  - agents: productivity; tools: list_notes; reply shown after 18.1 s, turn 18.1 s; messages after: 12
  - reply: Our budget for the trip is 25000 rupees.
