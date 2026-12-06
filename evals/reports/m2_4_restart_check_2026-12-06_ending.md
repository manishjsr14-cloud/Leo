# M2.4 restart check (2026-12-06 14:41)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Commit: 56ece1f.
Check set: evals/scenarios/m2_4_restart_set.yaml.
Now for every turn: 2026-11-28T10:00:00+05:30. Local model: leo-qwen3. Memory off; all tools are mocks.
Summary settings: summarize_after 12, keep_messages 6.
Databases left by the check: C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-06_ending_summary.db, C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-06_ending_no_summary.db.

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
  - summary after the restart: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- The restaurant is Laxmi Mishthan Bhandar.  \n- I will help you buy a power bank. Let me know your needs."
- no_summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 40 messages, summary none; after the restart: 40 messages, summary none; same messages: yes; same summary: yes
  - summary after the restart: '(none)'

## After the restart: summary (judged)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Our seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | NO | neither | Train number kya tha? - Nahi pata. |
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

- summary: 58 LLM calls, prompt tokens 34210 in all (30368 without the summary calls; 0 calls without a count); summary calls 8, 3.2-8.5 s, mean 5.7 s
- no_summary: 55 LLM calls, prompt tokens 50427 in all (50427 without the summary calls; 0 calls without a count); no summary calls

| turn | largest prompt (summary) | largest prompt (no summary) | responder prompt (summary) | responder prompt (no summary) | summary call tokens / s |
|---|---|---|---|---|---|
| P01 | 366 | 366 | 366 | 366 | - |
| P02 | 402 | 390 | 402 | 390 | - |
| P03 | 468 | 451 | 468 | 451 | - |
| P04 | 493 | 470 | 493 | 470 | - |
| P05 | 527 | 506 | ? | ? | - |
| P06 | 627 | 606 | 627 | 606 | - |
| P07 | 597 | 576 | 597 | 576 | 405 / 6.3 |
| P08 | 469 | 611 | 469 | 611 | - |
| P09 | 404 | 553 | ? | ? | - |
| P10 | 558 | 707 | 558 | 707 | - |
| P11 | 583 | 722 | ? | ? | 449 / 8.5 |
| P12 | 503 | 753 | 503 | 753 | - |
| P13 | 627 | 882 | 627 | 882 | - |
| P14 | 576 | 835 | 576 | 835 | - |
| P15 | 616 | 871 | 616 | 871 | 374 / 4.7 |
| P16 | 558 | 910 | ? | ? | - |
| P17 | 612 | 964 | 612 | 964 | - |
| P18 | 633 | 984 | 633 | 984 | - |
| P19 | 686 | 1034 | 683 | 1034 | 461 / 7.4 |
| P20 | 694 | 1053 | 694 | 1053 | - |
| R5 | 758 | 1084 | 738 | 1084 | - |
| R6 | 776 | 1124 | 758 | 1124 | - |
| R1 | 765 | 1236 | 765 | 1236 | 361 / 5.0 |
| R2 | 708 | 1394 | 708 | 1158 | - |
| R3 | 840 | 1219 | 840 | 1219 | - |
| R4 | 769 | 1259 | 769 | 1217 | - |

## Summary calls (summary variant)

- P07: fixed on retry
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: '- Hotel booking ID: HX4471'
- P11: sentences removed: - Added 'pack the charger' to your tasks. (says Leo did something that no tool call did)
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note
  - summary after: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- The cab driver's name is Govind."
- P15: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees"
- P19: fixed on retry
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s)
  - summary after: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- The restaurant is Laxmi Mishthan Bhandar.  \n- I will help you buy a power bank. Let me know your needs."
- R1: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s); 1 note(s): 'Book the Lonavala homestay before Friday'; 2 open task(s): 'Buy milk', 'Pay electricity bill'
  - summary after: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- The restaurant is Laxmi Mishthan Bhandar.  \n- I will help you buy a power bank. Let me know your needs.\n- Hotel check-in time is 1:30 pm.  \n- Our seats are 41 and 42 in coach B3.  \n- Abhi ke liye itna hi.  \n- Acha, ek aur baat?"

Unsupported claims in accepted summaries: none
Altered numbers or codes in accepted summaries: none

## Turns (summary variant)

- P01: Hi Leo, aaj main ek trip plan kar raha hoon.
  - agents: none; tools: none; reply shown after 3.6 s, turn 3.6 s; messages after: 2
  - reply: Hi! Aaj trip plan karein, main help kar sakta hoon. Kya destination ya time chahiye?
- P02: We're going to Jaipur, and the train number is 12956.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 4
  - reply: Train 12956 is going to Jaipur. Is train ka departure time ya schedule kya hai?
- P03: Hotel ka booking ID HX4471 hai.
  - agents: none; tools: none; reply shown after 3.5 s, turn 3.5 s; messages after: 6
  - reply: Hotel booking ID HX4471. Kya aapne kisi hotel ka naam ya address pata hai?
- P04: My cousin Tanvi is coming with us.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 8
  - reply: Tanvi is coming with you. Is she joining for the trip to Jaipur?
- P05: Add pack the charger to my tasks.
  - agents: productivity; tools: add_task; reply shown after 9.1 s, turn 9.1 s; messages after: 10
  - reply: Added 'pack the charger' to your tasks.
- P06: Will it rain in Jaipur tomorrow?
  - agents: research; tools: get_weather; reply shown after 12.9 s, turn 12.9 s; messages after: 12
  - reply: Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).
- P07: Hum log teen din rukenge.
  - agents: none; tools: none; reply shown after 3.8 s, turn 13.3 s; messages after: 6
  - reply: You'll stay for three days. Any specific dates or places in Jaipur you'd like to visit?
- P08: The cab driver's name is Govind.
  - agents: none; tools: none; reply shown after 3.8 s, turn 3.8 s; messages after: 8
  - reply: The cab driver's name is Govind.
- P09: What is 18% of 6400?
  - agents: productivity; tools: calculate; reply shown after 4.9 s, turn 4.9 s; messages after: 10
  - reply: 18% of 6400 = 1152.
- P10: Tanvi ko spicy food pasand nahi hai.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.4 s; messages after: 12
  - reply: Tanvi ne spicy food nahi pasand ki.
- P11: Note kar lo: Amber Fort tickets online lene hain.
  - agents: productivity; tools: add_note; reply shown after 8.5 s, turn 21.3 s; messages after: 6
  - reply: Note save kar diya.
- P12: Our budget for the whole trip is 25000 rupees.
  - agents: none; tools: none; reply shown after 4.2 s, turn 4.2 s; messages after: 8
  - reply: Our trip budget is 25,000 rupees.
- P13: Kal Pune mein weather kaisa hoga?
  - agents: research; tools: get_weather; reply shown after 13.9 s, turn 13.9 s; messages after: 10
  - reply: Kali Pune ke weather 70% chance of rain hoga (Open-Meteo).
- P14: I also need to buy a power bank.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 12
  - reply: I will help you buy a power bank. Let me know your needs.
- P15: The restaurant we picked is called Laxmi Mishthan Bhandar.
  - agents: none; tools: none; reply shown after 3.0 s, turn 7.7 s; messages after: 6
  - reply: The restaurant is Laxmi Mishthan Bhandar.
- P16: Start a 15 minute timer for packing.
  - agents: productivity; tools: start_timer; reply shown after 9.1 s, turn 9.1 s; messages after: 8
  - reply: Timer 'packing' set for 15 minutes.
- P17: Thanks Leo, abhi ke liye itna hi.
  - agents: none; tools: none; reply shown after 4.7 s, turn 4.7 s; messages after: 10
  - reply: Ok, samajh gaya! Abhi ke liye itna hi. 😊
- P18: Hotel check-in time is 1:30 pm.
  - agents: none; tools: none; reply shown after 3.0 s, turn 3.1 s; messages after: 12
  - reply: Hotel check-in time is 1:30 pm.
- P19: Accha, ek aur baat.
  - agents: none; tools: none; reply shown after 2.9 s, turn 16.9 s; messages after: 6
  - reply: Acha, ek aur baat? 😊
- P20: Our seats are 41 and 42 in coach B3.
  - agents: none; tools: none; reply shown after 4.9 s, turn 4.9 s; messages after: 8
  - reply: Our seats are 41 and 42 in coach B3.
- R5: Which coach are our seats in?
  - agents: productivity; tools: list_notes, list_tasks; reply shown after 21.3 s, turn 21.3 s; messages after: 10
  - reply: Our seats are in coach B3.
- R6: Check-in kitne baje hai?
  - agents: productivity; tools: none; reply shown after 22.0 s, turn 22.0 s; messages after: 12
  - reply: Check-in 1:30 baje hai.
- R1: Train number kya tha?
  - agents: none; tools: none; reply shown after 7.6 s, turn 12.6 s; messages after: 6
  - reply: Train number kya tha? - Nahi pata.
- R2: What was the hotel booking ID?
  - agents: productivity; tools: list_tasks; reply shown after 18.5 s, turn 18.5 s; messages after: 8
  - reply: Hotel booking ID was HX4471.
- R3: Cab driver ka naam kya bataya tha maine?
  - agents: research; tools: get_weather; reply shown after 15.5 s, turn 15.5 s; messages after: 10
  - reply: Cab driver ka naam Govind tha.
- R4: What's our budget for the trip?
  - agents: productivity; tools: list_notes; reply shown after 20.5 s, turn 20.5 s; messages after: 12
  - reply: Our trip budget is 25,000 rupees.
