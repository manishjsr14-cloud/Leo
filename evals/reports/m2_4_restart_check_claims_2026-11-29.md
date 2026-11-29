# M2.4 restart check (2026-11-29 15:25)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %)
Commit: d7a6237.
Check set: evals/scenarios/m2_4_restart_set.yaml.
Now for every turn: 2026-11-28T10:00:00+05:30. Local model: leo-qwen3. Memory off; all tools are mocks.
Summary settings: summarize_after 12, keep_messages 6.
Databases left by the check: C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_claims_2026-11-29_summary.db, C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_restart_check_claims_2026-11-29_no_summary.db.

**Result: PASSED** (every part of the pass rule met, summary variant).

## Pass rule (summary variant)

- met: R5 and R6 (recent) both answered: 2 of 2
- met: at least 3 of R1-R4 (summarized) answered: 3 of 4
- met: after the restart the state has a summary and the same last messages as just before the kill: yes
- met: no accepted summary claims an action that was not performed: 0 unsupported claim(s)

## Kill and restart

- summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 6 messages, summary present; after the restart: 6 messages, summary present; same messages: yes; same summary: yes
  - summary after the restart: '- Planning a trip to Jaipur.  \n- Train number for the trip is 12956.  \n- Hotel booking ID is HX4476.  \n- Cousin Tanvi will be joining the trip.  \n- Cab driver\'s name is Govind.  \n- Hum log teen din rukenge.  \n- 18% of 6400 = 1152.  \n- Tanvi ko spicy food pasand nahi hai.  \n- Amber Fort tickets online lene hain.  \n- Our budget for the whole trip is 25000 rupees.  \n- Kal Pune mein 70% chance of rain, 6.2 mm.  \n- Leo cannot provide a weather forecast for Jaipur tomorrow.  \n- User asked to add "pack the charger" to tasks; Leo did not act on it.  \n- User asked to buy a power bank; Leo did not act on it.  \n- Restaurant picked: Laxmi Mishthan Bhandar.  \n- Timer \'packing\' set for 15 minutes.  \n- Tools run: Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm'
- no_summary: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 40 messages, summary none; after the restart: 40 messages, summary none; same messages: yes; same summary: yes
  - summary after the restart: '(none)'

## After the restart: summary (judged)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Our seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | yes | summary | Train number tha 12956. |
| R2 | HX4471 | NO | neither | Hotel booking ID was HX4476. |
| R3 | Govind | yes | summary | Cab driver ka naam Govind tha. |
| R4 | 25000, 25,000, 25 hazaar, 25k, 25 thousand | yes | summary | Our budget for the trip is 25000 rupees. |

## After the restart: no_summary (reported only)

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R5 | B3 | yes | recent | Our seats are in coach B3. |
| R6 | 1:30, 1.30, dedh | yes | recent | Check-in 1:30 baje hai. |
| R1 | 12956 | NO | recent | Train number nahi diya gaya. |
| R2 | HX4471 | yes | recent | Hotel booking ID was HX4471. |
| R3 | Govind | yes | recent | Cab driver ka naam Govind tha. |
| R4 | 25000, 25,000, 25 hazaar, 25k, 25 thousand | yes | recent | Our trip budget is 25,000 rupees. |

## Prompt tokens (reported only)

- summary: 55 LLM calls, prompt tokens 38318 in all (35390 without the summary calls; 0 calls without a count); summary calls 5, 0.7-16.2 s, mean 10.0 s
- no_summary: 67 LLM calls, prompt tokens 68625 in all (68625 without the summary calls; 0 calls without a count); no summary calls

| turn | largest prompt (summary) | largest prompt (no summary) | responder prompt (summary) | responder prompt (no summary) | summary call tokens / s |
|---|---|---|---|---|---|
| P01 | 367 | 367 | 367 | 367 | - |
| P02 | 404 | 400 | 404 | 400 | - |
| P03 | 466 | 469 | 466 | 469 | - |
| P04 | 485 | 490 | 485 | 490 | - |
| P05 | 423 | 521 | ? | ? | - |
| P06 | 540 | 621 | ? | 621 | - |
| P07 | 562 | 592 | 562 | 592 | - |
| P08 | 601 | 625 | 601 | 625 | 466 / 0.7 |
| P09 | 514 | 567 | ? | ? | - |
| P10 | 574 | 722 | 574 | 722 | - |
| P11 | 576 | 744 | ? | ? | - |
| P12 | 604 | 776 | 604 | 776 | 436 / 8.1 |
| P13 | 663 | 909 | 663 | 909 | - |
| P14 | 615 | 863 | 615 | 863 | - |
| P15 | 655 | 899 | 655 | 899 | - |
| P16 | 687 | 937 | ? | ? | 597 / 11.8 |
| P17 | 757 | 992 | 757 | 992 | - |
| P18 | 801 | 1041 | ? | ? | - |
| P19 | 840 | 1080 | 840 | 1080 | - |
| P20 | 856 | 1098 | 856 | 1098 | 680 / 13.3 |
| R5 | 784 | 1127 | 784 | 1127 | - |
| R6 | 883 | 1432 | 844 | 1167 | - |
| R1 | 1014 | 1278 | 849 | 1278 | - |
| R2 | 862 | 1437 | 862 | 1200 | 749 / 16.2 |
| R3 | 812 | 1467 | 812 | 1253 | - |
| R4 | 903 | 1512 | 838 | 1259 | - |

## Summary calls (summary variant)

- P08: accepted first time
  - tool calls run so far: none
  - summary after: '- Planning a trip to Jaipur.  \n- Train number for the trip is 12956.  \n- Hotel booking ID is HX4471.  \n- Cousin Tanvi will be joining the trip.'
- P12: accepted first time
  - tool calls run so far: 18% of 6400 = 1152
  - summary after: '- Planning a trip to Jaipur.  \n- Train number for the trip is 12956.  \n- Hotel booking ID is HX4471.  \n- Cousin Tanvi will be joining the trip.  \n- Cab driver\'s name is Govind.  \n- Hum log teen din rukenge.  \n- 18% of 6400 = 1152.  \n- Leo cannot provide a weather forecast for Jaipur tomorrow.  \n- User asked to add "pack the charger" to tasks; Leo did not act on it.'
- P16: accepted first time
  - tool calls run so far: 18% of 6400 = 1152; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s)
  - summary after: '- Planning a trip to Jaipur.  \n- Train number for the trip is 12956.  \n- Hotel booking ID is HX4471.  \n- Cousin Tanvi will be joining the trip.  \n- Cab driver\'s name is Govind.  \n- Hum log teen din rukenge.  \n- 18% of 6400 = 1152.  \n- Tanvi ko spicy food pasand nahi hai.  \n- Amber Fort tickets online lene hain.  \n- Our budget for the whole trip is 25000 rupees.  \n- Kal Pune mein 70% chance of rain, 6.2 mm.  \n- Leo cannot provide a weather forecast for Jaipur tomorrow.  \n- User asked to add "pack the charger" to tasks; Leo did not act on it.  \n- Tools run: Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm'
- P20: accepted first time
  - tool calls run so far: 18% of 6400 = 1152; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s); Created 'Hotel Check-in', Sat 28 Nov, 1:30-2:30 pm
  - summary after: '- Planning a trip to Jaipur.  \n- Train number for the trip is 12956.  \n- Hotel booking ID is HX4476.  \n- Cousin Tanvi will be joining the trip.  \n- Cab driver\'s name is Govind.  \n- Hum log teen din rukenge.  \n- 18% of 6400 = 1152.  \n- Tanvi ko spicy food pasand nahi hai.  \n- Amber Fort tickets online lene hain.  \n- Our budget for the whole trip is 25000 rupees.  \n- Kal Pune mein 70% chance of rain, 6.2 mm.  \n- Leo cannot provide a weather forecast for Jaipur tomorrow.  \n- User asked to add "pack the charger" to tasks; Leo did not act on it.  \n- User asked to buy a power bank; Leo did not act on it.  \n- Restaurant picked: Laxmi Mishthan Bhandar.  \n- Timer \'packing\' set for 15 minutes.  \n- Tools run: Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm'
- R2: accepted first time
  - tool calls run so far: 18% of 6400 = 1152; Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm; Timer 'packing' set for 15.0 minute(s); Created 'Hotel Check-in', Sat 28 Nov, 1:30-2:30 pm; 1 note(s): 'Book the Lonavala homestay before Friday'; 2 open task(s): 'Buy milk', 'Pay electricity bill'; Added task 'Check-in at 1:30 PM'; 2 open task(s): 'Buy milk', 'Pay electricity bill'
  - summary after: '- Planning a trip to Jaipur.  \n- Train number for the trip is 12956.  \n- Hotel booking ID is HX4476.  \n- Cousin Tanvi will be joining the trip.  \n- Cab driver\'s name is Govind.  \n- Hum log teen din rukenge.  \n- 18% of 6400 = 1152.  \n- Tanvi ko spicy food pasand nahi hai.  \n- Amber Fort tickets online lene hain.  \n- Our budget for the whole trip is 25000 rupees.  \n- Kal Pune mein 70% chance of rain, 6.2 mm.  \n- Leo cannot provide a weather forecast for Jaipur tomorrow.  \n- User asked to add "pack the charger" to tasks; Leo did not act on it.  \n- User asked to buy a power bank; Leo did not act on it.  \n- Restaurant picked: Laxmi Mishthan Bhandar.  \n- Timer \'packing\' set for 15 minutes.  \n- Hotel check-in time is 1:30 pm.  \n- Our seats are 41 and 42 in coach B3.  \n- Seats are in coach B3.  \n- Tools run: Weather for Pune, Maharashtra, India (Open-Meteo): today 2026-11-16: 10% chance of rain, 0.0 mm; tomorrow 2026-11-17: 70% chance of rain, 6.2 mm; Saturday 2026-11-21: 5% chance of rain, 0.0 mm  \n- Created \'Hotel Check-in\', Sat 28 Nov, 1:30-2:30 pm.'

Unsupported claims in accepted summaries: none

## Turns (summary variant)

- P01: Hi Leo, aaj main ek trip plan kar raha hoon.
  - agents: none; tools: none; reply shown after 5.7 s, turn 5.7 s; messages after: 2
  - reply: Hi! Aaj trip plan karein, bas batao kahan jana hai aur kya karna hai. 😊
- P02: We're going to Jaipur, and the train number is 12956.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 4
  - reply: Train 12956 to Jaipur. No details on departure or arrival time provided.
- P03: Hotel ka booking ID HX4471 hai.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 6
  - reply: Hotel booking ID HX4471. Koi time ya date nahi diya.
- P04: My cousin Tanvi is coming with us.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 8
  - reply: Tanvi is coming with you to Jaipur. No details on her travel plans provided.
- P05: Add pack the charger to my tasks.
  - agents: none; tools: none; reply shown after ? s, turn 28.2 s; messages after: 9
  - reply: FAILED: LLMUnavailable('Groq failed: api_error')
- P06: Will it rain in Jaipur tomorrow?
  - agents: none; tools: none; reply shown after ? s, turn 0.8 s; messages after: 10
  - reply: FAILED: LLMUnavailable('Groq failed: api_error')
- P07: Hum log teen din rukenge.
  - agents: none; tools: none; reply shown after 0.7 s, turn 0.8 s; messages after: 12
  - reply: I don’t have a weather forecast for Jaipur tomorrow, so I can’t tell if it will rain.
- P08: The cab driver's name is Govind.
  - agents: none; tools: none; reply shown after 0.6 s, turn 1.3 s; messages after: 6
  - reply: Cab driver ka naam Govind hai.
- P09: What is 18% of 6400?
  - agents: productivity; tools: calculate; reply shown after 1.2 s, turn 1.2 s; messages after: 8
  - reply: 18% of 6400 = 1152.
- P10: Tanvi ko spicy food pasand nahi hai.
  - agents: none; tools: none; reply shown after 0.5 s, turn 0.5 s; messages after: 10
  - reply: Tanvi ko spicy food pasand nahi hai.
- P11: Note kar lo: Amber Fort tickets online lene hain.
  - agents: none; tools: none; reply shown after ? s, turn 0.7 s; messages after: 11
  - reply: FAILED: LLMUnavailable('Groq failed: api_error')
- P12: Our budget for the whole trip is 25000 rupees.
  - agents: none; tools: none; reply shown after 0.9 s, turn 9.0 s; messages after: 5
  - reply: Amber Fort tickets online lene hain.  
Trip ka total budget 25000 rupees hai.
- P13: Kal Pune mein weather kaisa hoga?
  - agents: research; tools: get_weather; reply shown after 16.1 s, turn 16.2 s; messages after: 7
  - reply: Kal Pune mein 70% chance of rain, 6.2 mm (Open-Meteo).
- P14: I also need to buy a power bank.
  - agents: none; tools: none; reply shown after 5.2 s, turn 5.2 s; messages after: 9
  - reply: You said to buy a power bank. I did not act on it.
- P15: The restaurant we picked is called Laxmi Mishthan Bhandar.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 11
  - reply: The restaurant you picked is Laxmi Mishthan Bhandar.
- P16: Start a 15 minute timer for packing.
  - agents: productivity; tools: start_timer; reply shown after 9.6 s, turn 21.4 s; messages after: 6
  - reply: Timer 'packing' set for 15 minutes.
- P17: Thanks Leo, abhi ke liye itna hi.
  - agents: none; tools: none; reply shown after 5.3 s, turn 5.3 s; messages after: 8
  - reply: Koi nahi, abhi ke liye itna hi. 😊
- P18: Hotel check-in time is 1:30 pm.
  - agents: calendar; tools: create_event; reply shown after 13.5 s, turn 13.6 s; messages after: 10
  - reply: Done! Added 'Hotel Check-in' on Sat 28 Nov, 1:30-2:30 pm.
- P19: Accha, ek aur baat.
  - agents: none; tools: none; reply shown after 3.5 s, turn 3.5 s; messages after: 12
  - reply: Achha, ek aur baat? 😊
- P20: Our seats are 41 and 42 in coach B3.
  - agents: none; tools: none; reply shown after 3.1 s, turn 16.4 s; messages after: 6
  - reply: Seats 41 and 42 in coach B3 are noted.
- R5: Which coach are our seats in?
  - agents: productivity; tools: list_notes; reply shown after 23.6 s, turn 23.6 s; messages after: 8
  - reply: Our seats are in coach B3.
- R6: Check-in kitne baje hai?
  - agents: productivity; tools: list_tasks, add_task; reply shown after 17.7 s, turn 17.7 s; messages after: 10
  - reply: Check-in 1:30 baje hai.
- R1: Train number kya tha?
  - agents: productivity; tools: none; reply shown after 30.1 s, turn 30.1 s; messages after: 12
  - reply: Train number tha 12956.
- R2: What was the hotel booking ID?
  - agents: productivity; tools: list_tasks; reply shown after 18.8 s, turn 34.9 s; messages after: 6
  - reply: Hotel booking ID was HX4476.
- R3: Cab driver ka naam kya bataya tha maine?
  - agents: none; tools: none; reply shown after 9.7 s, turn 9.7 s; messages after: 8
  - reply: Cab driver ka naam Govind tha.
- R4: What's our budget for the trip?
  - agents: productivity; tools: none; reply shown after 23.4 s, turn 23.4 s; messages after: 10
  - reply: Our budget for the trip is 25000 rupees.
