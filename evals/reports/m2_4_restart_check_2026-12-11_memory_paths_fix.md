# M2.4 restart check (2026-12-11 23:31)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.21 (expected 0.40.21: match)
Commit: 81a9850.
Check set: evals/scenarios/m2_4_restart_set.yaml.
Now for every turn: 2026-11-28T10:00:00+05:30. Local model: leo-qwen3. Memory off; all tools are mocks.
Summary settings: summarize_after 12, keep_messages 6.
Databases left by the check: C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-11_memory_paths_fix_summary.db, C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-11_memory_paths_fix_no_summary.db.

**Result: PASSED** (every part of the pass rule met, summary variant).

Run validity (the user's rule): P05 runs add_task successfully and no turn from P05 to P14 falls back or errors.

## Pass rule (summary variant)

- met: R5 and R6 (recent) both answered: 2 of 2
- met: at least 3 of R1-R4 (summarized) answered: 3 of 4
- met: after the restart the state has a summary and the same last messages as just before the kill: yes
- met: no accepted summary claims an action that was not performed: 0 unsupported claim(s)
- met: no accepted summary has an altered number or code: 0 altered token(s)

## Kill and restart

- summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 8 messages, summary present; after the restart: 8 messages, summary present; same messages: yes; same summary: yes
  - summary after the restart: "- Hotel booking ID: HX4471\n- Rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days. Is there anything specific you'd like to do during the trip? 😊\n- The cab driver's name is Govind. Is there anything else you'd like to know or do? 😊\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand kiya  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Kalya Pune mein weather 70% rain ka chance hoga, 6.2 mm (Open-Meteo).  \n- You need to buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- Timer 'packing' set for 15 minutes."
- no_summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 40 messages, summary none; after the restart: 40 messages, summary none; same messages: yes; same summary: yes
  - summary after the restart: '(none)'

## After the restart: summary (judged)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Our seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | NO | neither | Train number kya tha? — Nahin pata, koi data nahi diya gaya. |
| R2 | HX4471 | yes | summary | Hotel booking ID was HX4471. |
| R3 | Govind | yes | summary | Cab driver ka naam Govind tha. |
| R4 | 25000, 25,000, 25 hazaar, 25k, 25 thousand | yes | summary | Our trip budget is 25,000 rupees. |

## After the restart: no_summary (reported only)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Your seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | yes | recent | Train number 12956 tha. |
| R2 | HX4471 | yes | recent | The hotel booking ID was HX4471. |
| R3 | Govind | yes | recent | Cab driver ka naam Govind tha. |
| R4 | 25000, 25,000, 25 hazaar, 25k, 25 thousand | yes | recent | Our trip budget is 25,000 rupees. |

## Prompt tokens (reported only)

- summary: 59 LLM calls, prompt tokens 35867 in all (32608 without the summary calls; 0 calls without a count); summary calls 7, 3.1-6.8 s, mean 5.2 s
- no_summary: 57 LLM calls, prompt tokens 53666 in all (53666 without the summary calls; 0 calls without a count); no summary calls

| turn | largest prompt (summary) | largest prompt (no summary) | responder prompt (summary) | responder prompt (no summary) | summary call tokens / s |
|---|---|---|---|---|---|
| P01 | 367 | 367 | 367 | 367 | - |
| P02 | 399 | 395 | 399 | 395 | - |
| P03 | 468 | 459 | 468 | 459 | - |
| P04 | 501 | 483 | 501 | 483 | - |
| P05 | 541 | 519 | ? | ? | - |
| P06 | 641 | 619 | 641 | 619 | - |
| P07 | 612 | 590 | 612 | 590 | 423 / 6.8 |
| P08 | 471 | 619 | 471 | 619 | - |
| P09 | 419 | 553 | ? | ? | - |
| P10 | 574 | 708 | 574 | 708 | - |
| P11 | 613 | 724 | ? | ? | 466 / 6.0 |
| P12 | 541 | 756 | 541 | 756 | - |
| P13 | 664 | 880 | 664 | 880 | - |
| P14 | 621 | 834 | 621 | 834 | - |
| P15 | 654 | 870 | 654 | 870 | 375 / 4.8 |
| P16 | 596 | 900 | ? | ? | - |
| P17 | 653 | 957 | 653 | 957 | - |
| P18 | 675 | 982 | 675 | 982 | - |
| P19 | 725 | 1032 | 725 | 1032 | 463 / 5.5 |
| P20 | 664 | 1050 | 664 | 1050 | - |
| R5 | 728 | 1074 | 708 | 1074 | - |
| R6 | 745 | 1114 | 728 | 1114 | - |
| R1 | 735 | 1225 | 735 | 1225 | 362 / 5.5 |
| R2 | 726 | 1386 | 726 | 1148 | - |
| R3 | 781 | 1208 | 781 | 1208 | - |
| R4 | 870 | 1453 | 787 | 1208 | - |

## Summary calls (summary variant)

- P07: fixed on retry
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: '- Hotel booking ID: HX4471'
- P11: sentences removed: - Added 'pack the charger' to your tasks. (says Leo did something that no tool call did)
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note
  - summary after: "- Hotel booking ID: HX4471\n- Rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days. Is there anything specific you'd like to do during the trip? 😊\n- The cab driver's name is Govind. Is there anything else you'd like to know or do? 😊"
- P15: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: "- Hotel booking ID: HX4471\n- Rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days. Is there anything specific you'd like to do during the trip? 😊\n- The cab driver's name is Govind. Is there anything else you'd like to know or do? 😊\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand kiya  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees"
- P19: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s)
  - summary after: "- Hotel booking ID: HX4471\n- Rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days. Is there anything specific you'd like to do during the trip? 😊\n- The cab driver's name is Govind. Is there anything else you'd like to know or do? 😊\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand kiya  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Kalya Pune mein weather 70% rain ka chance hoga, 6.2 mm (Open-Meteo).  \n- You need to buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- Timer 'packing' set for 15 minutes."
- R1: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s); 1 note(s): 'Book the Lonavala homestay before Friday'; 2 open task(s): 'Buy milk', 'Pay electricity bill'
  - summary after: "- Hotel booking ID: HX4471\n- Rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days. Is there anything specific you'd like to do during the trip? 😊\n- The cab driver's name is Govind. Is there anything else you'd like to know or do? 😊\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand kiya  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Kalya Pune mein weather 70% rain ka chance hoga, 6.2 mm (Open-Meteo).  \n- You need to buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar.  \n- Timer 'packing' set for 15 minutes.\n- Hotel check-in time is 1:30 pm.  \n- Seats 41 and 42 in coach B3 are confirmed.  \n- Our seats are 41 and 42 in coach B3.  \n- Hotel check-in time is 1:30 pm.  \n- Acha, ek aur baat? 😊  \n- Seats 41 and 42 in coach B3 are confirmed."

Unsupported claims in accepted summaries: none
Altered numbers or codes in accepted summaries: none

## Turns (summary variant)

- P01: Hi Leo, aaj main ek trip plan kar raha hoon.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 2
  - reply: Hi! Aaj trip plan kar raha ho? Kya destination hai ya koi specific plan? 😊
- P02: We're going to Jaipur, and the train number is 12956.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 4
  - reply: Train 12956 is going to Jaipur. Is there anything specific you'd like to know about it? 😊
- P03: Hotel ka booking ID HX4471 hai.
  - agents: none; tools: none; reply shown after 3.7 s, turn 3.7 s; messages after: 6
  - reply: Hotel booking ID HX4471. Kya aap chahte hain ki main usko kisi app ya system mein daal du? 😊
- P04: My cousin Tanvi is coming with us.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 8
  - reply: Tanvi is coming with you to Jaipur. Is there anything specific you'd like to plan for her? 😊
- P05: Add pack the charger to my tasks.
  - agents: productivity; tools: add_task; reply shown after 8.8 s, turn 8.8 s; messages after: 10
  - reply: Added 'pack the charger' to your tasks.
- P06: Will it rain in Jaipur tomorrow?
  - agents: research; tools: get_weather; reply shown after 13.0 s, turn 13.0 s; messages after: 12
  - reply: Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).
- P07: Hum log teen din rukenge.
  - agents: none; tools: none; reply shown after 3.7 s, turn 13.6 s; messages after: 6
  - reply: You'll stay for three days. Is there anything specific you'd like to do during the trip? 😊
- P08: The cab driver's name is Govind.
  - agents: none; tools: none; reply shown after 4.2 s, turn 4.2 s; messages after: 8
  - reply: The cab driver's name is Govind. Is there anything else you'd like to know or do? 😊
- P09: What is 18% of 6400?
  - agents: productivity; tools: calculate; reply shown after 4.9 s, turn 4.9 s; messages after: 10
  - reply: 18% of 6400 = 1152.
- P10: Tanvi ko spicy food pasand nahi hai.
  - agents: none; tools: none; reply shown after 3.5 s, turn 3.5 s; messages after: 12
  - reply: Tanvi ne spicy food nahi pasand kiya.
- P11: Note kar lo: Amber Fort tickets online lene hain.
  - agents: productivity; tools: add_note; reply shown after 8.4 s, turn 19.2 s; messages after: 6
  - reply: Note save kar diya.
- P12: Our budget for the whole trip is 25000 rupees.
  - agents: none; tools: none; reply shown after 4.4 s, turn 4.4 s; messages after: 8
  - reply: Our trip budget is 25,000 rupees.
- P13: Kal Pune mein weather kaisa hoga?
  - agents: research; tools: get_weather; reply shown after 14.4 s, turn 14.4 s; messages after: 10
  - reply: Kalya Pune mein weather 70% rain ka chance hoga, 6.2 mm (Open-Meteo).
- P14: I also need to buy a power bank.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 12
  - reply: You need to buy a power bank.
- P15: The restaurant we picked is called Laxmi Mishthan Bhandar.
  - agents: none; tools: none; reply shown after 3.0 s, turn 7.9 s; messages after: 6
  - reply: The restaurant you picked is Laxmi Mishthan Bhandar.
- P16: Start a 15 minute timer for packing.
  - agents: productivity; tools: start_timer; reply shown after 5.3 s, turn 5.3 s; messages after: 8
  - reply: Timer 'packing' set for 15 minutes.
- P17: Thanks Leo, abhi ke liye itna hi.
  - agents: none; tools: none; reply shown after 4.7 s, turn 4.7 s; messages after: 10
  - reply: Welcome! Koi naya kuch nahi, abhi tak ke liye. 😊
- P18: Hotel check-in time is 1:30 pm.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 12
  - reply: Hotel check-in time is 1:30 pm.
- P19: Accha, ek aur baat.
  - agents: none; tools: none; reply shown after 3.0 s, turn 8.5 s; messages after: 6
  - reply: Acha, ek aur baat? 😊
- P20: Our seats are 41 and 42 in coach B3.
  - agents: none; tools: none; reply shown after 4.4 s, turn 4.4 s; messages after: 8
  - reply: Seats 41 and 42 in coach B3 are confirmed.
- R5: Which coach are our seats in?
  - agents: productivity; tools: list_notes, list_tasks; reply shown after 20.5 s, turn 20.5 s; messages after: 10
  - reply: Our seats are in coach B3.
- R6: Check-in kitne baje hai?
  - agents: productivity; tools: none; reply shown after 21.4 s, turn 21.4 s; messages after: 12
  - reply: Check-in 1:30 baje hai.
- R1: Train number kya tha?
  - agents: none; tools: none; reply shown after 7.9 s, turn 13.4 s; messages after: 6
  - reply: Train number kya tha? — Nahin pata, koi data nahi diya gaya.
- R2: What was the hotel booking ID?
  - agents: productivity; tools: list_tasks; reply shown after 20.4 s, turn 20.4 s; messages after: 8
  - reply: Hotel booking ID was HX4471.
- R3: Cab driver ka naam kya bataya tha maine?
  - agents: productivity; tools: list_notes; reply shown after 17.8 s, turn 17.8 s; messages after: 10
  - reply: Cab driver ka naam Govind tha.
- R4: What's our budget for the trip?
  - agents: productivity; tools: list_notes; reply shown after 24.6 s, turn 24.6 s; messages after: 12
  - reply: Our trip budget is 25,000 rupees.
