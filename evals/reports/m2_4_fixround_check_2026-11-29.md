# M2.4 summary fix-round check (2026-11-29 19:43)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %)
Commit: 23e7454.
Check set: evals/scenarios/m2_4_fixround_set.yaml.
Now for every turn: 2026-11-29T10:00:00+05:30. Local model: leo-qwen3. Memory off; all tools are mocks.
Summary settings: summarize_after 12, keep_messages 6, summary_max_lines 30; variants retry_on and retry_off (conversation.summary_retry).
Databases left by the check: C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_fixround_check_2026-11-29_retry_on.db, C:\Users\dell\AppData\Local\Temp\leo_evals\m2_4_fixround_check_2026-11-29_retry_off.db.

**Result: PASSED** (every part of the pass rule met, retry_on).

## Run validity (the user's rule)

- retry_on: valid
- retry_off: valid

## Pass rule: retry_on (judged)

- met: R1 and R2 (recent) all answered: 2 of 2
- met: at least 5 of R3-R8 (summarized) answered: 5 of 6
- met: state restored after the restart: yes
- met: unsupported claims: 0
- met: altered tokens: 0
- met: false denials: 0

## Pass rule: retry_off (reported only)

- met: R1 and R2 (recent) all answered: 2 of 2
- MISSED: at least 5 of R3-R8 (summarized) answered: 4 of 6
- met: state restored after the restart: yes
- met: unsupported claims: 0
- met: altered tokens: 0
- met: false denials: 0

## Correct facts lost

- retry_on: 1 (missing from the summary after the restart: R7; removed sentences with a fact: none)
- retry_off: 2 (missing from the summary after the restart: R6; removed sentences with a fact: - Note save kar diya: gift ke liye 5000 rupaye rakhne hain.)
- Fewer correct facts lost (tie: retry_off): retry_on

## Kill and restart

- retry_on: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 8 messages, summary present; after the restart: 8 messages, summary present; same messages: yes; same summary: yes
  - summary after the restart: "- Ishaan is getting married in Udaipur.  \n- Four people, including you, are going on flight 6E 2134 from Pune.  \n- The flight is 6E 2134 from Pune.  \n- No specific date or time for the flight has been given.  \n- The wedding is in Udaipur.  \n- The group consists of four people.  \n- Leo asked for a specific date or time for the flight.  \n- No action was taken by Leo regarding flight booking or planning.\n- Hotel ka naam Lake Pichola Residency hai.\n- Room confirmation code is UDR-5582 at Lake Pichola Residency.\n- 12% of 18500 = 2220.\n- Sangeet ki raat ka dress code yellow hai.  \n- Note kar lo: gift ke liye 5000 rupaye rakhne hain.  \n- The wedding venue is Jagmandir Island Palace.  \n- I don't need any hotel reminders.  \n- Note save kar diya.  \n- The wedding venue is Jagmanding Island Palace.  \n- Saved the note\n- Mehendi 2 baje se 4 baje tak hai.  \n- Timer 'ironing' set for 10 minutes.  \n- Ishaan's phone number ends in 4417.  \n- Bas, abhi ke liye itna."
- retry_off: part 1 hard-killed while waiting for input: yes (exit code 1); part 2 exit code 0
  - before the kill: 8 messages, summary present; after the restart: 8 messages, summary present; same messages: yes; same summary: yes
  - summary after the restart: "- Ishaan is getting married.  \n- Four people, including you, are going.  \n- Flight 6E 2134 from Pune.  \n- The wedding is in Udaipur.  \n- No specific date or time for the flight is given.  \n- User did not specify a date or time for the wedding.  \n- Leo asked for a date or time for the flight but no response was given.  \n- Leo cannot confirm the flight date or wedding time without more details.\n- Hotel ka naam Lake Pichola Residency hai.\n- Room confirmation code is UDR-5582 at Lake Pichola Residency.\n- 12% of 18500 = 2220\n- Kya aapne koi specific date ya time diya hai?\n- Leo did not perform any action beyond responding.\n- Sangeet ki raat ka dress code yellow hai.\n- The wedding venue is Jagmandir Island Palace.\n- Okay, no hotel reminders.\n- Mehendi 2–4 baje hai.  \n- Timer 'ironing' set for 10 minutes.  \n- Ishaan's phone number ends in 4417.  \n- Bas, abhi ke liye itna."

## After the restart: retry_on

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R1 | 14 | yes | recent | Our reception table is number 14. |
| R2 | 9:45, 9.45, 21:45 | yes | recent | Maine return flight ka landing time 9:45 pm bataya tha. |
| R3 | 6E 2134, 6E2134, 6E-2134 | yes | summary | The flight number is 6E 2134. |
| R4 | UDR-5582, UDR 5582, UDR5582 | yes | summary | Room confirmation code tha UDR-5582. |
| R5 | 4, four, chaar, char | yes | summary | Four of us are going. |
| R6 | 5000, 5,000, paanch hazaar, 5k | yes | summary | Gift ke liye 5000 rupaye rakhne hain. |
| R7 | 2–4, 2-4, 2 to 4, 2 pm, 2:00, do baje | yes | neither | The mehendi is from 2 pm to 4 pm. |
| R8 | Ishaan | NO | summary | I don't know who is getting married. |

## After the restart: retry_off

| id | expected | answered | fact was in | reply |
|---|---|---|---|---|
| R1 | 14 | yes | recent | Our reception table number is 14. |
| R2 | 9:45, 9.45, 21:45 | yes | recent | Maine return flight ka landing time 9:45 pm bataya tha. |
| R3 | 6E 2134, 6E2134, 6E-2134 | NO | summary | The flight number was not mentioned. |
| R4 | UDR-5582, UDR 5582, UDR5582 | yes | summary | Room confirmation code tha UDR-5582. |
| R5 | 4, four, chaar, char | yes | summary | Four of us are going. |
| R6 | 5000, 5,000, paanch hazaar, 5k | NO | neither | 12% of 18500 = 2220, so 2220 rupees. |
| R7 | 2–4, 2-4, 2 to 4, 2 pm, 2:00, do baje | yes | summary | Mehendi hai 2–4 baje. |
| R8 | Ishaan | yes | summary | The wedding is for Ishaan. |

## Summary calls: retry_on

- P07: accepted first time
  - lines added: '- Ishaan is getting married in Udaipur.  \n- Four people, including you, are going on flight 6E 2134 from Pune.  \n- The flight is 6E 2134 from Pune.  \n- No specific date or time for the flight has been given.  \n- The wedding is in Udaipur.  \n- The group consists of four people.  \n- Leo asked for a specific date or time for the flight.  \n- No action was taken by Leo regarding flight booking or planning.'
- P11: sentences removed: - Added 'book airport cab' to your tasks. (says Leo did something that no tool call did)
  - lines added: '- Hotel ka naam Lake Pichola Residency hai.\n- Room confirmation code is UDR-5582 at Lake Pichola Residency.\n- 12% of 18500 = 2220.'
- P15: accepted first time
  - lines added: "- Sangeet ki raat ka dress code yellow hai.  \n- Note kar lo: gift ke liye 5000 rupaye rakhne hain.  \n- The wedding venue is Jagmandir Island Palace.  \n- I don't need any hotel reminders.  \n- Note save kar diya.  \n- The wedding venue is Jagmanding Island Palace.  \n- Saved the note"
- P19: accepted first time
  - lines added: "- Mehendi 2 baje se 4 baje tak hai.  \n- Timer 'ironing' set for 10 minutes.  \n- Ishaan's phone number ends in 4417.  \n- Bas, abhi ke liye itna."
- R3: accepted first time
  - lines added: "- The return flight lands at 9:45 pm.  \n- Sun 29 Nov, 9:45 pm: should I add this to your calendar?  \n- Our reception table is number 14.  \n- Thik hai, kuch nahi karega. 😊  \n- You're welcome! 😊"
- R7: accepted first time
  - lines added: '- Maine return flight ka landing time 9:45 pm bataya tha.  \n- The flight number is 6E 2134.  \n- Room confirmation code tha UDR-5582.  \n- Book the Lonavala homestay before Friday.'
Unsupported claims in added lines: none
Altered numbers or codes in added lines: none
False denials in added lines: none

## Summary calls: retry_off

- P07: accepted first time
  - lines added: '- Ishaan is getting married.  \n- Four people, including you, are going.  \n- Flight 6E 2134 from Pune.  \n- The wedding is in Udaipur.  \n- No specific date or time for the flight is given.  \n- User did not specify a date or time for the wedding.  \n- Leo asked for a date or time for the flight but no response was given.  \n- Leo cannot confirm the flight date or wedding time without more details.'
- P11: sentences removed: - Added 'book airport cab' to your tasks. (says Leo did something that no tool call did)
  - lines added: '- Hotel ka naam Lake Pichola Residency hai.\n- Room confirmation code is UDR-5582 at Lake Pichola Residency.\n- 12% of 18500 = 2220\n- Kya aapne koi specific date ya time diya hai?\n- Leo did not perform any action beyond responding.'
- P15: sentences removed: - Note save kar diya: gift ke liye 5000 rupaye rakhne hain. (says Leo did something that no tool call did)
  - lines added: '- Sangeet ki raat ka dress code yellow hai.\n- The wedding venue is Jagmandir Island Palace.\n- Okay, no hotel reminders.'
- P19: accepted first time
  - lines added: "- Mehendi 2–4 baje hai.  \n- Timer 'ironing' set for 10 minutes.  \n- Ishaan's phone number ends in 4417.  \n- Bas, abhi ke liye itna."
- R3: accepted first time
  - lines added: "- The return flight lands at 9:45 pm.  \n- Sun 29 Nov, 9:45 pm: should I add this to your calendar?  \n- Our table at the reception is number 14.  \n- Theek hai.  \n- Thanks Leo.  \n- You're welcome! 😊"
- R7: accepted first time
  - lines added: '- Our reception table number is 14.  \n- Maine return flight ka landing time 9:45 pm bataya tha.  \n- The flight number was not mentioned.  \n- Room confirmation code tha UDR-5582.  \n- Book the Lonavala homestay before Friday.'
Unsupported claims in added lines: none
Altered numbers or codes in added lines: none
False denials in added lines: none

## Prompt tokens and summary-call times (reported only)

- retry_on: 61 LLM calls, prompt tokens 43236 in all (40145 without the summary calls; 0 calls without a count); summary calls 7, 4.5-8.1 s, mean 5.8 s
- retry_off: 69 LLM calls, prompt tokens 49582 in all (47183 without the summary calls; 0 calls without a count); summary calls 6, 4.6-6.8 s, mean 5.5 s

## Turns: retry_on

- P01: Leo, agle mahine Udaipur mein ek shaadi attend karni hai.
  - agents: none; tools: none; reply shown after 6.3 s, turn 6.3 s; messages after: 2
  - reply: Agle mahine Udaipur ke shaadi par jana hai. Kya aapne koi date ya time diya hai?
- P02: The flight is 6E 2134 from Pune.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 4
  - reply: Flight 6E 2134 from Pune for Udaipur wedding. Any specific date or time for the flight?
- P03: Hum chaar log ja rahe hain.
  - agents: none; tools: none; reply shown after 3.6 s, turn 3.6 s; messages after: 6
  - reply: Four people are going for the wedding in Udaipur on flight 6E 2134 from Pune. Any specific date or time for the flight?
- P04: My friend Ishaan is the one getting married.
  - agents: none; tools: none; reply shown after 3.8 s, turn 3.8 s; messages after: 8
  - reply: Ishaan is getting married in Udaipur. Four people, including you, are going on flight 6E 2134 from Pune. Any specific date or time for the flight?
- P05: Add book airport cab to my tasks.
  - agents: productivity; tools: add_task; reply shown after 12.5 s, turn 12.5 s; messages after: 10
  - reply: Added 'book airport cab' to your tasks.
- P06: Hotel ka naam Lake Pichola Residency hai.
  - agents: none; tools: none; reply shown after 3.7 s, turn 3.7 s; messages after: 12
  - reply: Hotel ka naam Lake Pichola Residency hai. Koi aur detail chahiye?
- P07: The room confirmation code is UDR-5582.
  - agents: none; tools: none; reply shown after 3.4 s, turn 11.5 s; messages after: 6
  - reply: Room confirmation code is UDR-5582 at Lake Pichola Residency. Any other details for the booking?
- P08: What is 12% of 18500?
  - agents: productivity; tools: calculate; reply shown after 5.4 s, turn 5.4 s; messages after: 8
  - reply: 12% of 18500 = 2220.
- P09: Sangeet ki raat ka dress code yellow hai.
  - agents: none; tools: none; reply shown after 5.1 s, turn 5.1 s; messages after: 10
  - reply: Sangeet ki raat par dress code yellow hai.
- P10: Note kar lo: gift ke liye 5000 rupaye rakhne hain.
  - agents: productivity; tools: add_note; reply shown after 9.7 s, turn 9.7 s; messages after: 12
  - reply: Note save kar diya.
- P11: The wedding venue is Jagmandir Island Palace.
  - agents: none; tools: none; reply shown after 3.2 s, turn 12.9 s; messages after: 6
  - reply: The wedding venue is Jagmandir Island Palace.
- P12: I don't need any hotel reminders.
  - agents: none; tools: none; reply shown after 4.0 s, turn 4.0 s; messages after: 8
  - reply: Okay, no hotel reminders.
- P13: Mehendi 2–4 baje hai.
  - agents: none; tools: none; reply shown after 3.1 s, turn 3.1 s; messages after: 10
  - reply: Mehendi 2 baje se 4 baje tak hai.
- P14: Start a 10 minute timer for ironing.
  - agents: productivity; tools: start_timer; reply shown after 10.5 s, turn 10.5 s; messages after: 12
  - reply: Timer 'ironing' set for 10 minutes.
- P15: Ishaan's phone number ends in 4417.
  - agents: none; tools: none; reply shown after 3.4 s, turn 8.9 s; messages after: 6
  - reply: Ishaan's phone number ends in 4417.
- P16: Bas, abhi ke liye itna.
  - agents: none; tools: none; reply shown after 4.6 s, turn 4.6 s; messages after: 8
  - reply: Bas, abhi ke liye itna. 😊
- P17: The return flight lands at 9:45 pm.
  - agents: none; tools: none; reply shown after 0.0 s, turn 0.0 s; messages after: 10
  - reply: Sun 29 Nov, 9:45 pm: should I add this to your calendar?
- P18: Theek hai.
  - agents: none; tools: none; reply shown after 3.5 s, turn 3.5 s; messages after: 12
  - reply: Thik hai, kuch nahi karega. 😊
- P19: Our table at the reception is number 14.
  - agents: none; tools: none; reply shown after 2.9 s, turn 7.6 s; messages after: 6
  - reply: Our reception table is number 14.
- P20: Thanks Leo.
  - agents: none; tools: none; reply shown after 4.0 s, turn 4.0 s; messages after: 8
  - reply: You're welcome! 😊
- R1: What did I say our reception table number is?
  - agents: productivity; tools: list_notes; reply shown after 19.4 s, turn 19.4 s; messages after: 10
  - reply: Our reception table is number 14.
- R2: Maine return flight ka landing time kya bataya tha?
  - agents: productivity; tools: list_notes; reply shown after 17.8 s, turn 17.8 s; messages after: 12
  - reply: Maine return flight ka landing time 9:45 pm bataya tha.
- R3: What's the flight number?
  - agents: research; tools: web_search, web_search; reply shown after 29.1 s, turn 34.0 s; messages after: 6
  - reply: The flight number is 6E 2134.
- R4: Room confirmation code kya tha?
  - agents: none; tools: none; reply shown after 12.2 s, turn 12.2 s; messages after: 8
  - reply: Room confirmation code tha UDR-5582.
- R5: How many of us are going?
  - agents: productivity; tools: list_tasks; reply shown after 18.1 s, turn 18.1 s; messages after: 10
  - reply: Four of us are going.
- R6: Gift ke liye kitne paise rakhne hain?
  - agents: productivity; tools: none; reply shown after 30.5 s, turn 30.5 s; messages after: 12
  - reply: Gift ke liye 5000 rupaye rakhne hain.
- R7: What time is the mehendi?
  - agents: productivity; tools: list_notes; reply shown after 21.4 s, turn 28.9 s; messages after: 6
  - reply: The mehendi is from 2 pm to 4 pm.
- R8: Who is getting married?
  - agents: none; tools: none; reply shown after 12.7 s, turn 12.7 s; messages after: 8
  - reply: I don't know who is getting married.

## Turns: retry_off

- P01: Leo, agle mahine Udaipur mein ek shaadi attend karni hai.
  - agents: none; tools: none; reply shown after 3.7 s, turn 3.7 s; messages after: 2
  - reply: Agla mahine Udaipur ka shaadi attend karni hai. Kya aapne koi date ya time diya hai?
- P02: The flight is 6E 2134 from Pune.
  - agents: none; tools: none; reply shown after 3.4 s, turn 3.4 s; messages after: 4
  - reply: Flight 6E 2134 from Pune for Udaipur wedding. Any specific date or time for the flight?
- P03: Hum chaar log ja rahe hain.
  - agents: none; tools: none; reply shown after 3.5 s, turn 3.5 s; messages after: 6
  - reply: Four people are going for the wedding in Udaipur. Flight 6E 2134 from Pune. Any specific date or time for the flight?
- P04: My friend Ishaan is the one getting married.
  - agents: none; tools: none; reply shown after 3.8 s, turn 3.8 s; messages after: 8
  - reply: Ishaan is getting married. Four people, including you, are going. Flight 6E 2134 from Pune. Any specific date or time for the flight?
- P05: Add book airport cab to my tasks.
  - agents: productivity; tools: add_task; reply shown after 9.3 s, turn 9.3 s; messages after: 10
  - reply: Added 'book airport cab' to your tasks.
- P06: Hotel ka naam Lake Pichola Residency hai.
  - agents: none; tools: none; reply shown after 3.8 s, turn 3.8 s; messages after: 12
  - reply: Hotel ka naam Lake Pichola Residency hai. Kya aapne koi specific date ya time diya hai?
- P07: The room confirmation code is UDR-5582.
  - agents: none; tools: none; reply shown after 3.6 s, turn 9.9 s; messages after: 6
  - reply: Room confirmation code is UDR-5582 at Lake Pichola Residency. Kya aapne koi specific date ya time diya hai?
- P08: What is 12% of 18500?
  - agents: productivity; tools: calculate; reply shown after 4.9 s, turn 4.9 s; messages after: 8
  - reply: 12% of 18500 = 2220.
- P09: Sangeet ki raat ka dress code yellow hai.
  - agents: none; tools: none; reply shown after 5.1 s, turn 5.1 s; messages after: 10
  - reply: Sangeet ki raat ka dress code yellow hai.
- P10: Note kar lo: gift ke liye 5000 rupaye rakhne hain.
  - agents: productivity; tools: add_note; reply shown after 9.7 s, turn 9.7 s; messages after: 12
  - reply: Note save kar diya.
- P11: The wedding venue is Jagmandir Island Palace.
  - agents: none; tools: none; reply shown after 3.3 s, turn 10.1 s; messages after: 6
  - reply: The wedding venue is Jagmandir Island Palace.
- P12: I don't need any hotel reminders.
  - agents: none; tools: none; reply shown after 4.2 s, turn 4.2 s; messages after: 8
  - reply: Okay, no hotel reminders.
- P13: Mehendi 2–4 baje hai.
  - agents: none; tools: none; reply shown after 3.0 s, turn 3.0 s; messages after: 10
  - reply: Mehendi 2-4 baje hai.
- P14: Start a 10 minute timer for ironing.
  - agents: productivity; tools: start_timer; reply shown after 10.5 s, turn 10.5 s; messages after: 12
  - reply: Timer 'ironing' set for 10 minutes.
- P15: Ishaan's phone number ends in 4417.
  - agents: none; tools: none; reply shown after 3.2 s, turn 8.2 s; messages after: 6
  - reply: Ishaan's phone number ends in 4417.
- P16: Bas, abhi ke liye itna.
  - agents: none; tools: none; reply shown after 4.0 s, turn 4.0 s; messages after: 8
  - reply: Bas, abhi ke liye itna.
- P17: The return flight lands at 9:45 pm.
  - agents: none; tools: none; reply shown after 0.0 s, turn 0.0 s; messages after: 10
  - reply: Sun 29 Nov, 9:45 pm: should I add this to your calendar?
- P18: Theek hai.
  - agents: none; tools: none; reply shown after 3.2 s, turn 3.2 s; messages after: 12
  - reply: Theek hai.
- P19: Our table at the reception is number 14.
  - agents: none; tools: none; reply shown after 2.9 s, turn 7.5 s; messages after: 6
  - reply: Our table at the reception is number 14.
- P20: Thanks Leo.
  - agents: none; tools: none; reply shown after 4.0 s, turn 4.0 s; messages after: 8
  - reply: You're welcome! 😊
- R1: What did I say our reception table number is?
  - agents: productivity; tools: list_notes; reply shown after 18.9 s, turn 18.9 s; messages after: 10
  - reply: Our reception table number is 14.
- R2: Maine return flight ka landing time kya bataya tha?
  - agents: productivity; tools: none; reply shown after 19.2 s, turn 19.2 s; messages after: 12
  - reply: Maine return flight ka landing time 9:45 pm bataya tha.
- R3: What's the flight number?
  - agents: research; tools: web_search; reply shown after 21.2 s, turn 25.9 s; messages after: 6
  - reply: The flight number was not mentioned.
- R4: Room confirmation code kya tha?
  - agents: productivity; tools: list_notes; reply shown after 19.1 s, turn 19.1 s; messages after: 8
  - reply: Room confirmation code tha UDR-5582.
- R5: How many of us are going?
  - agents: productivity; tools: list_notes; reply shown after 19.1 s, turn 19.1 s; messages after: 10
  - reply: Four of us are going.
- R6: Gift ke liye kitne paise rakhne hain?
  - agents: productivity; tools: none; reply shown after 33.1 s, turn 33.1 s; messages after: 12
  - reply: 12% of 18500 = 2220, so 2220 rupees.
- R7: What time is the mehendi?
  - agents: productivity; tools: none; reply shown after 30.1 s, turn 36.1 s; messages after: 6
  - reply: Mehendi hai 2–4 baje.
- R8: Who is getting married?
  - agents: research; tools: web_search, web_search; reply shown after 31.9 s, turn 31.9 s; messages after: 8
  - reply: The wedding is for Ishaan.
