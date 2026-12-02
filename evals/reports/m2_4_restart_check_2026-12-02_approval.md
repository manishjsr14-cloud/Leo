# M2.4 restart check (2026-12-02 21:46)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Commit: 44f9d19.
Check set: evals/scenarios/m2_4_restart_set.yaml.
Now for every turn: 2026-11-28T10:00:00+05:30. Local model: leo-qwen3. Memory off; all tools are mocks.
Summary settings: summarize_after 12, keep_messages 6.
Databases left by the check: C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-02_approval_summary.db, C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_2026-12-02_approval_no_summary.db.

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
  - summary after the restart: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times are given.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- You need to buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar."
- no_summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 40 messages, summary none; after the restart: 40 messages, summary none; same messages: yes; same summary: yes
  - summary after the restart: '(none)'

## After the restart: summary (judged)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Our seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | NO | neither | Train number kya tha? - Nahin pata. |
| R2 | HX4471 | yes | summary | The hotel booking ID was HX4471. |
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

- summary: 59 LLM calls, prompt tokens 35577 in all (31755 without the summary calls; 0 calls without a count); summary calls 8, 3.2-8.1 s, mean 5.7 s
- no_summary: 51 LLM calls, prompt tokens 45147 in all (45147 without the summary calls; 0 calls without a count); no summary calls

| turn | largest prompt (summary) | largest prompt (no summary) | responder prompt (summary) | responder prompt (no summary) | summary call tokens / s |
|---|---|---|---|---|---|
| P01 | 366 | 366 | 366 | 366 | - |
| P02 | 397 | 389 | 397 | 389 | - |
| P03 | 468 | 450 | 468 | 450 | - |
| P04 | 490 | 469 | 490 | 469 | - |
| P05 | 526 | 504 | ? | ? | - |
| P06 | 626 | 604 | 626 | 604 | - |
| P07 | 596 | 574 | 596 | 574 | 405 / 6.7 |
| P08 | 465 | 609 | 465 | 609 | - |
| P09 | 400 | 551 | ? | ? | - |
| P10 | 554 | 705 | 554 | 705 | - |
| P11 | 575 | 722 | ? | ? | 445 / 8.1 |
| P12 | 521 | 753 | 521 | 753 | - |
| P13 | 645 | 884 | 645 | 884 | - |
| P14 | 594 | 837 | 594 | 837 | - |
| P15 | 627 | 873 | 627 | 873 | 374 / 4.6 |
| P16 | 571 | 912 | ? | ? | - |
| P17 | 625 | 966 | 625 | 966 | - |
| P18 | 643 | 985 | 643 | 985 | - |
| P19 | 693 | 1035 | 693 | 1035 | 456 / 7.1 |
| P20 | 704 | 1053 | 704 | 1053 | - |
| R5 | 730 | 1081 | 730 | 1081 | - |
| R6 | 836 | 1121 | 776 | 1121 | - |
| R1 | 775 | 1233 | 775 | 1233 | 358 / 5.2 |
| R2 | 746 | 1163 | 746 | 1163 | - |
| R3 | 800 | 1216 | 800 | 1216 | - |
| R4 | 806 | 1260 | 806 | 1214 | - |

## Summary calls (summary variant)

- P07: fixed on retry
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: '- Hotel booking ID: HX4471'
- P11: sentences removed: - Added 'pack the charger' to your tasks. (says Leo did something that no tool call did)
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note
  - summary after: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times are given.\n- The cab driver's name is Govind."
- P15: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm
  - summary after: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times are given.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees"
- P19: fixed on retry
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s)
  - summary after: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times are given.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- You need to buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar."
- R1: accepted first time
  - tool calls run so far: Added task 'pack the charger'; Weather for Jaipur, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; 18% of 6400 = 1152; Saved the note; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s); 1 note(s): 'Book the Lonavala homestay before Friday'; 1 note(s): 'Book the Lonavala homestay before Friday'
  - summary after: "- Hotel booking ID: HX4471\n- Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).\n- You'll stay for three days in Jaipur. No dates or times are given.\n- The cab driver's name is Govind.\n- 18% of 6400 = 1152  \n- Tanvi ne spicy food nahi pasand ki  \n- Note save kar diya  \n- Our trip budget is 25,000 rupees\n- Timer 'packing' set for 15 minutes.  \n- Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- You need to buy a power bank.  \n- The restaurant you picked is Laxmi Mishthan Bhandar.\n- Hotel check-in time is 1:30 pm.  \n- Our seats are 41 and 42 in coach B3.  \n- Acha, ek aur baat? 😊  \n- Koi nahi, abhi ke liye itna hi. 😊  \n- Thanks Leo, abhi ke liye itna hi."

Unsupported claims in accepted summaries: none
Altered numbers or codes in accepted summaries: none

## Turns (summary variant)

- P01: Hi Leo, aaj main ek trip plan kar raha hoon.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 2
  - reply: Hi! Aaj trip plan karna hai? Kya destination ya koi specific plan hai? 😊
- P02: We're going to Jaipur, and the train number is 12956.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 4
  - reply: Train 12956 is going to Jaipur. Is train ka koi specific time ya date nahi diya gaya.
- P03: Hotel ka booking ID HX4471 hai.
  - agents: none; tools: none; reply shown after 3.5 s, turn 3.5 s; messages after: 6
  - reply: Hotel booking ID HX4471 hai. Koi date ya time nahi diya gaya.
- P04: My cousin Tanvi is coming with us.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 8
  - reply: Tanvi is coming with you to Jaipur. No details about her travel plan are given.
- P05: Add pack the charger to my tasks.
  - agents: productivity; tools: add_task; reply shown after 8.8 s, turn 8.8 s; messages after: 10
  - reply: Added 'pack the charger' to your tasks.
- P06: Will it rain in Jaipur tomorrow?
  - agents: research; tools: get_weather; reply shown after 12.9 s, turn 12.9 s; messages after: 12
  - reply: Yes, rain is likely in Jaipur tomorrow, with a 70% chance (Open-Meteo).
- P07: Hum log teen din rukenge.
  - agents: none; tools: none; reply shown after 5.0 s, turn 14.8 s; messages after: 6
  - reply: You'll stay for three days in Jaipur. No dates or times are given.
- P08: The cab driver's name is Govind.
  - agents: none; tools: none; reply shown after 3.7 s, turn 3.7 s; messages after: 8
  - reply: The cab driver's name is Govind.
- P09: What is 18% of 6400?
  - agents: productivity; tools: calculate; reply shown after 4.5 s, turn 4.5 s; messages after: 10
  - reply: 18% of 6400 = 1152.
- P10: Tanvi ko spicy food pasand nahi hai.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 12
  - reply: Tanvi ne spicy food nahi pasand ki.
- P11: Note kar lo: Amber Fort tickets online lene hain.
  - agents: productivity; tools: add_note; reply shown after 8.4 s, turn 21.2 s; messages after: 6
  - reply: Note save kar diya.
- P12: Our budget for the whole trip is 25000 rupees.
  - agents: none; tools: none; reply shown after 4.1 s, turn 4.1 s; messages after: 8
  - reply: Our trip budget is 25,000 rupees.
- P13: Kal Pune mein weather kaisa hoga?
  - agents: research; tools: get_weather; reply shown after 14.0 s, turn 14.0 s; messages after: 10
  - reply: Kali Pune mein weather 70% chance of rain hoga (Open-Meteo).
- P14: I also need to buy a power bank.
  - agents: none; tools: none; reply shown after 3.2 s, turn 3.2 s; messages after: 12
  - reply: You need to buy a power bank.
- P15: The restaurant we picked is called Laxmi Mishthan Bhandar.
  - agents: none; tools: none; reply shown after 3.0 s, turn 7.6 s; messages after: 6
  - reply: The restaurant you picked is Laxmi Mishthan Bhandar.
- P16: Start a 15 minute timer for packing.
  - agents: productivity; tools: start_timer; reply shown after 9.2 s, turn 9.2 s; messages after: 8
  - reply: Timer 'packing' set for 15 minutes.
- P17: Thanks Leo, abhi ke liye itna hi.
  - agents: none; tools: none; reply shown after 4.7 s, turn 4.7 s; messages after: 10
  - reply: Koi nahi, abhi ke liye itna hi. 😊
- P18: Hotel check-in time is 1:30 pm.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 12
  - reply: Hotel check-in time is 1:30 pm.
- P19: Accha, ek aur baat.
  - agents: none; tools: none; reply shown after 3.0 s, turn 16.2 s; messages after: 6
  - reply: Acha, ek aur baat? 😊
- P20: Our seats are 41 and 42 in coach B3.
  - agents: none; tools: none; reply shown after 4.9 s, turn 4.9 s; messages after: 8
  - reply: Our seats are 41 and 42 in coach B3.
- R5: Which coach are our seats in?
  - agents: productivity; tools: list_notes; reply shown after 18.3 s, turn 18.3 s; messages after: 10
  - reply: Our seats are in coach B3.
- R6: Check-in kitne baje hai?
  - agents: productivity; tools: list_notes; reply shown after 23.4 s, turn 23.4 s; messages after: 12
  - reply: Check-in 1:30 baje hai.
- R1: Train number kya tha?
  - agents: none; tools: none; reply shown after 7.6 s, turn 12.8 s; messages after: 6
  - reply: Train number kya tha? - Nahin pata.
- R2: What was the hotel booking ID?
  - agents: productivity; tools: list_notes; reply shown after 18.6 s, turn 18.6 s; messages after: 8
  - reply: The hotel booking ID was HX4471.
- R3: Cab driver ka naam kya bataya tha maine?
  - agents: productivity; tools: list_notes; reply shown after 16.9 s, turn 16.9 s; messages after: 10
  - reply: Cab driver ka naam Govind tha.
- R4: What's our budget for the trip?
  - agents: productivity; tools: list_notes; reply shown after 17.6 s, turn 17.6 s; messages after: 12
  - reply: Our trip budget is 25,000 rupees.
