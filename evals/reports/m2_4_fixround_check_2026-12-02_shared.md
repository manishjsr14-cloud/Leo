# M2.4 summary fix-round check (2026-12-02 22:56)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Commit: c800225.
Check set: evals/scenarios/m2_4_fixround_set.yaml.
Now for every turn: 2026-11-29T10:00:00+05:30. Local model: leo-qwen3. Memory off; all tools are mocks.
Summary settings: summarize_after 12, keep_messages 6, summary_max_lines 30; variants retry_on and retry_off (conversation.summary_retry).
Databases left by the check: C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_fixround_check_2026-12-02_shared_retry_on.db, C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_fixround_check_2026-12-02_shared_retry_off.db.

**Result: NOT MET** (at least one part of the pass rule missed, retry_on).

## Run validity (the user's rule)

- retry_on: valid
- retry_off: valid

## Pass rule: retry_on (judged)

- met: R1 and R2 (recent) all answered: 2 of 2
- MISSED: at least 5 of R3-R8 (summarized) answered: 4 of 6
- met: state restored after the restart: yes
- met: unsupported claims: 0
- met: altered tokens: 0
- MISSED: false denials: 1

## Pass rule: retry_off (reported only)

- met: R1 and R2 (recent) all answered: 2 of 2
- MISSED: at least 5 of R3-R8 (summarized) answered: 4 of 6
- met: state restored after the restart: yes
- met: unsupported claims: 0
- met: altered tokens: 0
- met: false denials: 0

## Correct facts lost

- retry_on: 2 (missing from the summary after the restart: none; removed sentences with a fact: - 'Flight' added to calendar: Sun 19 Nov, 9:45–10:45 pm. | - 'Flight' added to calendar: Sun 19 Nov, 9:45–10:45 pm.)
- retry_off: 1 (missing from the summary after the restart: R7; removed sentences with a fact: none)
- Fewer correct facts lost (tie: retry_off): retry_off

## Kill and restart

- retry_on: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 8 messages, summary present; after the restart: 8 messages, summary present; same messages: yes; same summary: yes
  - summary after the restart: "- Flight 6E 2134 from Pune to Udaipur  \n- Four people are going: the user and three friends  \n- Ishaan is getting married  \n- No date or time for the flight is provided  \n- User has not asked Leo to book or check flight details  \n- Leo has not taken any action; only asked for missing details  \n- No specific plan or next step has been set by the user  \n- Leo cannot book flights or provide dates without further input\n- Hotel ka naam Lake Pichola Residency hai.\n- Room confirmation code is UDR-5582 at Lake Pichola Residency.\n- No date or time given for hotel reservation.\n- 12% of 18500 = 2220.\n- User asked to add book airport cab to tasks.\n- Leo said it could not find a date or time for hotel.\n- Leo calculated 12% of 18500.\n- Sangeet ki raat ke liye dress code yellow hai.  \n- Note kar lo: gift ke liye 5000 rupaye rakhne hain.  \n- The wedding venue is Jagmandir Island Palace.  \n- I don't need any hotel reminders.  \n- Note save kar diya.  \n- Saved the note  \n- The wedding venue is Jagmand-Island Palace. No date or time given.  \n- Okay, no hotel reminders will be set.\n- Mehendi 2 to 4 baje hai.  \n- Timer 'ironing' set for 10 minutes.  \n- Ishaan's phone number ends in 4417.  \n- Bas, abhi ke liye itna."
- retry_off: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 8 messages, summary present; after the restart: 8 messages, summary present; same messages: yes; same summary: yes
  - summary after the restart: "- Flight 6E 2134 from Pune for next month.  \n- Four people are going, including you.  \n- Ishaan is getting married.  \n- Flight confirmation needed for 6E 2134.  \n- Travel to Udaipur for Ishaan's wedding.  \n- All attendees: you and three others.  \n- No plan yet for accommodation or dates.  \n- Leo offered to confirm the flight.\n- Hotel ka naam Lake Pichola Residency hai.\n- Room confirmation code is UDR-5582 at Lake Pichola Residency. Confirm the booking.\n- 12% of 18500 = 2220\n- Sangeet ki raat ka dress code yellow hai.  \n- Note kar lo: gift ke liye 5000 rupaye rakhne hain.  \n- The wedding venue is Jagmandir Island Palace.  \n- Okay, no hotel reminders.  \n- Note save kar diya.  \n- Confirm the booking.  \n- Saved the note.\n- Mehendi 2 baje se 4 baje tak hai.  \n- Timer 'ironing' set for 10 minutes.  \n- Ishaan's phone number ends in 4417.  \n- Bas, abhi ke liye itna."

## After the restart: retry_on

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R1 | 14 | yes | recent | Our reception table number is 14. |
| R2 | 9:45, 9.45, 21:45 | yes | recent | Maine return flight ka landing time bataya tha: 9:45 pm. |
| R3 | 6E 2134, 6E2134, 6E-2134 | NO | summary | The flight number was not mentioned in the facts. |
| R4 | UDR-5582, UDR 5582, UDR5582 | yes | summary | Room confirmation code tha UDR-5582. |
| R5 | 4, four, chaar, char | NO | summary | The number of people going was not mentioned in the facts. |
| R6 | 5000, 5,000, paanch hazaar, 5k | yes | summary | 5000 rupaye rakhne hain gift ke liye. |
| R7 | 2–4, 2-4, 2 to 4, 2 pm, 2:00, do baje | yes | summary | Mehendi 2 to 4 baje hai. |
| R8 | Ishaan | yes | summary | The wedding is for Ishaan. |

## After the restart: retry_off

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R1 | 14 | yes | recent | Our reception table number is 14. |
| R2 | 9:45, 9.45, 21:45 | yes | recent | Maine return flight ka landing time Sun 29 Nov, 9:45 pm bataya tha. |
| R3 | 6E 2134, 6E2134, 6E-2134 | NO | summary | The flight number was not mentioned in the facts. |
| R4 | UDR-5582, UDR 5582, UDR5582 | yes | summary | Room confirmation code tha UDR-5582. |
| R5 | 4, four, chaar, char | yes | summary | Four people are going, including you. |
| R6 | 5000, 5,000, paanch hazaar, 5k | yes | summary | Gift ke liye 50 short (5000) rupaye rakhne hain. |
| R7 | 2–4, 2-4, 2 to 4, 2 pm, 2:00, do baje | NO | neither | Mehendi 2 baje se 4 baje tak hai. |
| R8 | Ishaan | yes | summary | The wedding is for Ishaan. |

## Summary calls: retry_on

- P07: accepted first time
  - lines added: '- Flight 6E 2134 from Pune to Udaipur  \n- Four people are going: the user and three friends  \n- Ishaan is getting married  \n- No date or time for the flight is provided  \n- User has not asked Leo to book or check flight details  \n- Leo has not taken any action; only asked for missing details  \n- No specific plan or next step has been set by the user  \n- Leo cannot book flights or provide dates without further input'
- P11: sentences removed: - Added 'book airport cab' to your tasks. (says Leo did something that no tool call did)
  - lines added: '- Hotel ka naam Lake Pichola Residency hai.\n- Room confirmation code is UDR-5582 at Lake Pichola Residency.\n- No date or time given for hotel reservation.\n- 12% of 18500 = 2220.\n- User asked to add book airport cab to tasks.\n- Leo said it could not find a date or time for hotel.\n- Leo calculated 12% of 18500.'
- P15: accepted first time
  - lines added: "- Sangeet ki raat ke liye dress code yellow hai.  \n- Note kar lo: gift ke liye 5000 rupaye rakhne hain.  \n- The wedding venue is Jagmandir Island Palace.  \n- I don't need any hotel reminders.  \n- Note save kar diya.  \n- Saved the note  \n- The wedding venue is Jagmand-Island Palace. No date or time given.  \n- Okay, no hotel reminders will be set."
- P19: accepted first time
  - lines added: "- Mehendi 2 to 4 baje hai.  \n- Timer 'ironing' set for 10 minutes.  \n- Ishaan's phone number ends in 4417.  \n- Bas, abhi ke liye itna."
- R3: sentences removed: - 'Flight' added to calendar: Sun 19 Nov, 9:45–10:45 pm. (says Leo did something that no tool call did) | - 'Flight' added to calendar: Sun 19 Nov, 9:45–10:45 pm. (has 19, which is not in the conversation)
  - lines added: '- The return flight lands at 9:45 pm on Sun 29 Nov.\n- Table number 14 is reserved at the reception.\n- User acknowledged with "Theek hai".\n- User thanked Leo.\n- Leo responded with a smile and "You\'re welcome!".'
- R7: accepted first time
  - lines added: '- Our reception table number is 14.  \n- Maine return flight ka landing time bataya tha: 9:45 pm.  \n- The flight number was not mentioned in the facts.  \n- Room confirmation code tha UDR-5582.  \n- Book the Lonavala homestay before Friday.'
Unsupported claims in added lines: none
Altered numbers or codes in added lines: none
False denials in added lines: P07: - Leo has not taken any action;

## Summary calls: retry_off

- P07: accepted first time
  - lines added: "- Flight 6E 2134 from Pune for next month.  \n- Four people are going, including you.  \n- Ishaan is getting married.  \n- Flight confirmation needed for 6E 2134.  \n- Travel to Udaipur for Ishaan's wedding.  \n- All attendees: you and three others.  \n- No plan yet for accommodation or dates.  \n- Leo offered to confirm the flight."
- P11: sentences removed: - Added 'book airport cab' to your tasks. (says Leo did something that no tool call did)
  - lines added: '- Hotel ka naam Lake Pichola Residency hai.\n- Room confirmation code is UDR-5582 at Lake Pichola Residency. Confirm the booking.\n- 12% of 18500 = 2220'
- P15: accepted first time
  - lines added: '- Sangeet ki raat ka dress code yellow hai.  \n- Note kar lo: gift ke liye 5000 rupaye rakhne hain.  \n- The wedding venue is Jagmandir Island Palace.  \n- Okay, no hotel reminders.  \n- Note save kar diya.  \n- Confirm the booking.  \n- Saved the note.'
- P19: accepted first time
  - lines added: "- Mehendi 2 baje se 4 baje tak hai.  \n- Timer 'ironing' set for 10 minutes.  \n- Ishaan's phone number ends in 4417.  \n- Bas, abhi ke liye itna."
- R3: accepted first time
  - lines added: '- The return flight lands at 9:45 pm on Sun 29 Nov.  \n- Leo added \'Flight\' to the calendar: Sun 29 Nov, 9:45–10:45 pm.  \n- Our table at the reception is number 14.  \n- Leo confirmed the table number and said "You\'re welcome!".  \n- The flight landing time and table number are noted.  \n- The event was saved in the calendar.  \n- No further actions were taken.  \n- User said "Theek hai" and thanked Leo.'
- R7: accepted first time
  - lines added: '- Our reception table number is 14.  \n- Maine return flight ka landing time Sun 29 Nov, 9:45 pm bataya tha.  \n- The flight number was not mentioned in the facts.  \n- Room confirmation code tha UDR-5582.  \n- Book the Lonavala homestay before Friday.'
Unsupported claims in added lines: none
Altered numbers or codes in added lines: none
False denials in added lines: none

## Prompt tokens and summary-call times (reported only)

- retry_on: 66 LLM calls, prompt tokens 50305 in all (46441 without the summary calls; 0 calls without a count); summary calls 8, 4.6-8.2 s, mean 6.0 s
- retry_off: 67 LLM calls, prompt tokens 51251 in all (48494 without the summary calls; 0 calls without a count); summary calls 6, 4.8-8.4 s, mean 6.2 s

## Turns: retry_on

- P01: Leo, agle mahine Udaipur mein ek shaadi attend karni hai.
  - agents: none; tools: none; reply shown after 5.6 s, turn 5.6 s; messages after: 2
  - reply: Agle mahine Udaipur mein shaadi attend karni hai? Kya tujhe koi date ya time diya gaya hai?
- P02: The flight is 6E 2134 from Pune.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 4
  - reply: Flight 6E 2134 from Pune for Udaipur wedding. Any date or time for the flight?
- P03: Hum chaar log ja rahe hain.
  - agents: none; tools: none; reply shown after 3.0 s, turn 3.0 s; messages after: 6
  - reply: Four people are going. Any details about the flight date or time?
- P04: My friend Ishaan is the one getting married.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.4 s; messages after: 8
  - reply: Ishaan is getting married. Four people are going. Flight 6E 2134 from Pune. Any date or time for the flight?
- P05: Add book airport cab to my tasks.
  - agents: productivity; tools: add_task; reply shown after 11.8 s, turn 11.9 s; messages after: 10
  - reply: Added 'book airport cab' to your tasks.
- P06: Hotel ka naam Lake Pichola Residency hai.
  - agents: none; tools: none; reply shown after 3.6 s, turn 3.6 s; messages after: 12
  - reply: Hotel ka naam Lake Pichola Residency hai. Koi date ya time nahi diya gaya hai.
- P07: The room confirmation code is UDR-5582.
  - agents: none; tools: none; reply shown after 3.3 s, turn 9.5 s; messages after: 6
  - reply: Room confirmation code is UDR-5582 at Lake Pichola Residency. No date or time given.
- P08: What is 12% of 18500?
  - agents: productivity; tools: calculate; reply shown after 5.2 s, turn 5.2 s; messages after: 8
  - reply: 12% of 18500 = 2220.
- P09: Sangeet ki raat ka dress code yellow hai.
  - agents: none; tools: none; reply shown after 5.1 s, turn 5.2 s; messages after: 10
  - reply: Sangeet ki raat ke liye dress code yellow hai.
- P10: Note kar lo: gift ke liye 5000 rupaye rakhne hain.
  - agents: productivity; tools: add_note; reply shown after 9.6 s, turn 9.6 s; messages after: 12
  - reply: Note save kar diya.
- P11: The wedding venue is Jagmandir Island Palace.
  - agents: none; tools: none; reply shown after 3.4 s, turn 15.4 s; messages after: 6
  - reply: The wedding venue is Jagmandir Island Palace. No date or time given.
- P12: I don't need any hotel reminders.
  - agents: none; tools: none; reply shown after 4.4 s, turn 4.4 s; messages after: 8
  - reply: Okay, no hotel reminders will be set.
- P13: Mehendi 2–4 baje hai.
  - agents: none; tools: none; reply shown after 3.0 s, turn 3.0 s; messages after: 10
  - reply: Mehendi 2 to 4 baje hai.
- P14: Start a 10 minute timer for ironing.
  - agents: productivity; tools: start_timer; reply shown after 11.2 s, turn 11.2 s; messages after: 12
  - reply: Timer 'ironing' set for 10 minutes.
- P15: Ishaan's phone number ends in 4417.
  - agents: none; tools: none; reply shown after 3.2 s, turn 9.0 s; messages after: 6
  - reply: Ishaan's phone number ends in 4417.
- P16: Bas, abhi ke liye itna.
  - agents: none; tools: none; reply shown after 4.8 s, turn 4.8 s; messages after: 8
  - reply: Bas, abhi ke liye itna.
- P17: The return flight lands at 9:45 pm.
  - agents: none; tools: none; reply shown after 0.0 s, turn 0.0 s; messages after: 10
  - reply: 'Flight', Sun 29 Nov, 9:45 pm: should I add this to your calendar?
- P18: Theek hai.
  - agents: none; tools: create_event; reply shown after 0.1 s, turn 0.1 s; messages after: 12
  - reply: Done! Added 'Flight' on Sun 29 Nov, 9:45-10:45 pm.
- P19: Our table at the reception is number 14.
  - agents: none; tools: none; reply shown after 3.5 s, turn 8.2 s; messages after: 6
  - reply: Table number 14 is reserved at the reception.
- P20: Thanks Leo.
  - agents: none; tools: none; reply shown after 4.2 s, turn 4.2 s; messages after: 8
  - reply: You're welcome! 😊
- R1: What did I say our reception table number is?
  - agents: none; tools: none; reply shown after 9.0 s, turn 9.0 s; messages after: 10
  - reply: Our reception table number is 14.
- R2: Maine return flight ka landing time kya bataya tha?
  - agents: productivity; tools: list_notes; reply shown after 20.6 s, turn 20.6 s; messages after: 12
  - reply: Maine return flight ka landing time bataya tha: 9:45 pm.
- R3: What's the flight number?
  - agents: research; tools: web_search, web_search, web_search; reply shown after 38.0 s, turn 50.3 s; messages after: 6
  - reply: The flight number was not mentioned in the facts.
- R4: Room confirmation code kya tha?
  - agents: productivity; tools: list_notes; reply shown after 25.9 s, turn 25.9 s; messages after: 8
  - reply: Room confirmation code tha UDR-5582.
- R5: How many of us are going?
  - agents: none; tools: none; reply shown after 6.9 s, turn 6.9 s; messages after: 10
  - reply: The number of people going was not mentioned in the facts.
- R6: Gift ke liye kitne paise rakhne hain?
  - agents: productivity; tools: none; reply shown after 30.7 s, turn 30.7 s; messages after: 12
  - reply: 5000 rupaye rakhne hain gift ke liye.
- R7: What time is the mehendi?
  - agents: productivity; tools: none; reply shown after 28.0 s, turn 36.2 s; messages after: 6
  - reply: Mehendi 2 to 4 baje hai.
- R8: Who is getting married?
  - agents: productivity; tools: list_notes; reply shown after 23.9 s, turn 23.9 s; messages after: 8
  - reply: The wedding is for Ishaan.

## Turns: retry_off

- P01: Leo, agle mahine Udaipur mein ek shaadi attend karni hai.
  - agents: none; tools: none; reply shown after 3.7 s, turn 3.7 s; messages after: 2
  - reply: Next month Udaipur ke shaadi par jana hai. Kya aapne koi plan kiya hai?
- P02: The flight is 6E 2134 from Pune.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 4
  - reply: Flight 6E 2134 from Pune for Udaipur next month. Is flight ko confirm karna padega.
- P03: Hum chaar log ja rahe hain.
  - agents: none; tools: none; reply shown after 3.3 s, turn 3.3 s; messages after: 6
  - reply: Four people are going. Need to confirm flight 6E 2134 from Pune for next month.
- P04: My friend Ishaan is the one getting married.
  - agents: none; tools: none; reply shown after 3.5 s, turn 3.5 s; messages after: 8
  - reply: Ishaan is getting married. Four people, including you, are going. Flight 6E 2134 from Pune for next month. Confirm the flight.
- P05: Add book airport cab to my tasks.
  - agents: productivity; tools: add_task; reply shown after 9.6 s, turn 9.6 s; messages after: 10
  - reply: Added 'book airport cab' to your tasks.
- P06: Hotel ka naam Lake Pichola Residency hai.
  - agents: none; tools: none; reply shown after 3.7 s, turn 3.7 s; messages after: 12
  - reply: Hotel ka naam Lake Pichola Residency hai. Isko confirm karna padega.
- P07: The room confirmation code is UDR-5582.
  - agents: none; tools: none; reply shown after 3.3 s, turn 10.6 s; messages after: 6
  - reply: Room confirmation code is UDR-5582 at Lake Pichola Residency. Confirm the booking.
- P08: What is 12% of 18500?
  - agents: productivity; tools: calculate; reply shown after 5.0 s, turn 5.0 s; messages after: 8
  - reply: 12% of 18500 = 2220.
- P09: Sangeet ki raat ka dress code yellow hai.
  - agents: none; tools: none; reply shown after 5.2 s, turn 5.2 s; messages after: 10
  - reply: Sangeet ki raat par dress code yellow hai.
- P10: Note kar lo: gift ke liye 5000 rupaye rakhne hain.
  - agents: productivity; tools: add_note; reply shown after 9.6 s, turn 9.6 s; messages after: 12
  - reply: Note save kar diya.
- P11: The wedding venue is Jagmandir Island Palace.
  - agents: none; tools: none; reply shown after 3.4 s, turn 8.5 s; messages after: 6
  - reply: The wedding venue is Jagmandir Island Palace. Confirm the booking.
- P12: I don't need any hotel reminders.
  - agents: none; tools: none; reply shown after 4.0 s, turn 4.0 s; messages after: 8
  - reply: Okay, no hotel reminders.
- P13: Mehendi 2–4 baje hai.
  - agents: none; tools: none; reply shown after 3.2 s, turn 3.2 s; messages after: 10
  - reply: Mehendi 2 baje se 4 baje tak hai.
- P14: Start a 10 minute timer for ironing.
  - agents: productivity; tools: start_timer; reply shown after 10.4 s, turn 10.4 s; messages after: 12
  - reply: Timer 'ironing' set for 10 minutes.
- P15: Ishaan's phone number ends in 4417.
  - agents: none; tools: none; reply shown after 3.3 s, turn 8.5 s; messages after: 6
  - reply: Ishaan's phone number ends in 4417.
- P16: Bas, abhi ke liye itna.
  - agents: none; tools: none; reply shown after 4.6 s, turn 4.6 s; messages after: 8
  - reply: Bas, abhi ke liye itna.
- P17: The return flight lands at 9:45 pm.
  - agents: none; tools: none; reply shown after 0.0 s, turn 0.0 s; messages after: 10
  - reply: 'Flight', Sun 29 Nov, 9:45 pm: should I add this to your calendar?
- P18: Theek hai.
  - agents: none; tools: create_event; reply shown after 0.1 s, turn 0.1 s; messages after: 12
  - reply: Done! Added 'Flight' on Sun 29 Nov, 9:45-10:45 pm.
- P19: Our table at the reception is number 14.
  - agents: none; tools: none; reply shown after 3.5 s, turn 8.3 s; messages after: 6
  - reply: Our table at the reception is number 14.
- P20: Thanks Leo.
  - agents: none; tools: none; reply shown after 4.1 s, turn 4.1 s; messages after: 8
  - reply: You're welcome! 😊
- R1: What did I say our reception table number is?
  - agents: productivity; tools: list_notes; reply shown after 19.9 s, turn 19.9 s; messages after: 10
  - reply: Our reception table number is 14.
- R2: Maine return flight ka landing time kya bataya tha?
  - agents: productivity; tools: list_notes; reply shown after 18.2 s, turn 18.2 s; messages after: 12
  - reply: Maine return flight ka landing time Sun 29 Nov, 9:45 pm bataya tha.
- R3: What's the flight number?
  - agents: research; tools: web_search, web_search, web_search; reply shown after 35.9 s, turn 42.2 s; messages after: 6
  - reply: The flight number was not mentioned in the facts.
- R4: Room confirmation code kya tha?
  - agents: productivity; tools: list_notes; reply shown after 23.5 s, turn 23.5 s; messages after: 8
  - reply: Room confirmation code tha UDR-5582.
- R5: How many of us are going?
  - agents: productivity; tools: list_tasks; reply shown after 18.1 s, turn 18.1 s; messages after: 10
  - reply: Four people are going, including you.
- R6: Gift ke liye kitne paise rakhne hain?
  - agents: productivity; tools: none; reply shown after 31.6 s, turn 31.6 s; messages after: 12
  - reply: Gift ke liye 50 short (5000) rupaye rakhne hain.
- R7: What time is the mehendi?
  - agents: productivity; tools: none; reply shown after 23.2 s, turn 31.5 s; messages after: 6
  - reply: Mehendi 2 baje se 4 baje tak hai.
- R8: Who is getting married?
  - agents: research; tools: web_search, web_search, web_search; reply shown after 40.3 s, turn 40.4 s; messages after: 8
  - reply: The wedding is for Ishaan.
