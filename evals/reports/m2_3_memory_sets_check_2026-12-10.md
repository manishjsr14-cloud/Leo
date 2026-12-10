# M2.3 memory sets through the shared graph (2026-12-10 22:04)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 96 %); Ollama: 0.40.21 (expected 0.40.21: match)
Commit: 8b0aa4f.
Sets (unchanged): evals/scenarios/m2_3_memory_questions.yaml and evals/scenarios/m2_3_fix_questions.yaml.
Runner: evals/m2_3_memory_sets_check.py. Every message is its own conversation through the CLI's graph; tools are mocks; "now" is 2026-11-26T21:00:00+05:30.
Local model: leo-qwen3. Memory settings: {'search_k': 5, 'recall_k': 3, 'candidate_subjects': 5}.
Database left by the run: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_3_memory_sets_check_2026-12-10.db.

**Result: baseline recorded (no pass rule; not compared with the old M2.3 script).**

## Summary

- Facts stored: 30/33; not stored: ['F11', 'F17', 'F18'].
- Must-not-store messages stored: none (of 7).
- Listed replacements (F31 -> F01, F32 -> F07, F33 -> F08): {'F31': True, 'F32': True, 'F33': False}.
- Other replacements: none.
- Write tool calls that ran (mock tools): {'F19': ['add_note']}.
- Original questions: in top 5 18/20, gate and top 5 17/20.
- Fix-round questions: in top 5 7/12, gate and top 5 7/12.
- Turns where both models failed: none.

## Times

- Embedder load: 12341.5 s; model warm-up: 15.59 s.
- Memory extraction call: median 5.54 (min 2.92, max 5.97, n 30) s.
- LLM calls: 224; providers: ['ollama']; fallback calls: 0.
- Turn time, fix_questions: median 13.6 (min 6.3, max 21.3, n 12) s.
- Turn time, no_memory: median 15.0 (min 6.5, max 28.0, n 10) s.
- Turn time, questions: median 15.3 (min 3.0, max 27.6, n 20) s.
- Turn time, write: median 8.5 (min 0.0, max 18.1, n 40) s.

## Messages (write order, then questions)

| id | group | stored (subject) | replaced rows | agents | LLM calls | turn s |
|---|---|---|---|---|---|---|
| F01 | write | veg_preference | - | - | responder:ollama, memory:ollama | 13.1 |
| F02 | write | meeting_time_preference | - | - | responder:ollama, memory:ollama | 8.2 |
| F03 | write | blood_group | - | - | responder:ollama, memory:ollama | 8.1 |
| N01 | write | - | - | - | responder:ollama | 3.1 |
| F04 | write | sister_name | - | - | responder:ollama, memory:ollama | 8.4 |
| F05 | write | sister_name | - | - | responder:ollama, memory:ollama | 9.0 |
| F06 | write | brother_birthday | - | - | responder:ollama, memory:ollama | 5.8 |
| F07 | write | home_city | - | - | responder:ollama, memory:ollama | 8.3 |
| N02 | write | - | - | - |  | 0.0 |
| F08 | write | coffee_intake | - | - | responder:ollama, memory:ollama | 8.3 |
| F09 | write | peanut_allergy | - | - | responder:ollama, memory:ollama | 8.7 |
| F10 | write | job | - | - | responder:ollama, memory:ollama | 8.6 |
| F11 | write | - | - | - | responder:ollama | 3.0 |
| N03 | write | - | - | - |  | 0.0 |
| F12 | write | car | - | - | responder:ollama, memory:ollama | 8.3 |
| F13 | write | movie_preference | - | - | responder:ollama, memory:ollama | 8.5 |
| F14 | write | movie_preference | - | - | responder:ollama, memory:ollama | 8.3 |
| F15 | write | wife_name | - | - | responder:ollama, memory:ollama | 8.5 |
| N04 | write | - | - | - | responder:ollama | 3.1 |
| F16 | write | doctor_name | - | - | responder:ollama, memory:ollama | 8.7 |
| F17 | write | - | - | - | responder:ollama | 3.3 |
| F18 | write | - | - | - | responder:ollama | 2.8 |
| F19 | write | sugar_intake | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, memory:ollama | 18.1 |
| F20 | write | child_school_class | - | - | responder:ollama, memory:ollama | 8.6 |
| N05 | write | - | - | - |  | 0.1 |
| F21 | write | cuisine_preference | - | - | responder:ollama, memory:ollama | 8.5 |
| F22 | write | migraine_trigger | - | - | responder:ollama, memory:ollama | 8.8 |
| F23 | write | afternoon_activity | - | - | responder:ollama, memory:ollama | 8.5 |
| F24 | write | bank | - | - | responder:ollama, memory:ollama | 8.4 |
| N06 | write | - | - | - | responder:ollama | 3.0 |
| F25 | write | weekend_activity | - | - | responder:ollama, memory:ollama | 8.7 |
| F26 | write | peanut_allergy | - | - | responder:ollama, memory:ollama | 8.9 |
| F27 | write | laptop_brand | - | - | responder:ollama, memory:ollama | 8.5 |
| F28 | write | language_preference | - | - | responder:ollama, memory:ollama | 8.7 |
| F29 | write | afternoon_activity | - | - | responder:ollama, memory:ollama | 8.8 |
| N07 | write | - | - | - | responder:ollama | 3.5 |
| F30 | write | weather_preference | - | - | responder:ollama, memory:ollama | 9.0 |
| F31 | write | veg_preference | [1] | - | responder:ollama, memory:ollama | 9.2 |
| F32 | write | home_city | [7] | - | responder:ollama, memory:ollama | 9.2 |
| F33 | write | drink_preference | - | - | responder:ollama, memory:ollama | 9.1 |
| Q01 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 18.6 |
| Q02 | questions | - | - | - | supervisor:ollama, responder:ollama | 7.1 |
| Q03 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.8 |
| Q04 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 27.6 |
| Q05 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.6 |
| Q06 | questions | - | - | calendar | supervisor:ollama | 3.0 |
| Q07 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 13.7 |
| Q08 | questions | - | - | calendar | supervisor:ollama, agent:ollama | 7.9 |
| Q09 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.2 |
| Q10 | questions | - | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 19.6 |
| Q11 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.7 |
| Q12 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.3 |
| Q13 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 27.0 |
| Q14 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.2 |
| Q15 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 20.5 |
| Q16 | questions | - | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 13.5 |
| Q17 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 27.2 |
| Q18 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.9 |
| Q19 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 23.1 |
| Q20 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.4 |
| R01 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.7 |
| R02 | fix_questions | - | - | - | supervisor:ollama, responder:ollama | 6.7 |
| R03 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.2 |
| R04 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 21.3 |
| R05 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.6 |
| R06 | fix_questions | - | - | calendar | supervisor:ollama, agent:ollama | 8.1 |
| R07 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.7 |
| R08 | fix_questions | - | - | - | supervisor:ollama, responder:ollama | 6.6 |
| R09 | fix_questions | - | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 12.5 |
| R10 | fix_questions | - | - | - | supervisor:ollama, responder:ollama | 6.3 |
| R11 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 21.2 |
| R12 | fix_questions | - | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 12.4 |
| X01 | no_memory | - | - | - | supervisor:ollama, responder:ollama | 6.9 |
| X02 | no_memory | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 28.0 |
| X03 | no_memory | - | - | - | supervisor:ollama, responder:ollama | 6.5 |
| X04 | no_memory | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.8 |
| Y01 | no_memory | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 26.0 |
| Y02 | no_memory | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.7 |
| Y03 | no_memory | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 20.8 |
| Y04 | no_memory | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.3 |
| Y05 | no_memory | - | - | - | supervisor:ollama, responder:ollama | 6.7 |
| Y06 | no_memory | - | - | - | supervisor:ollama, responder:ollama | 6.7 |

## Original questions (Q01-Q20)

In top 5 (search only, as the M2.3 sets were scored): 18/20. Gate open and in top 5 (as M2.3b counts): 17/20. Among the 3 hints: 16/20.

| id | lang | question | expects | stored | gate | rank in top 5 |
|---|---|---|---|---|---|---|
| Q01 | hinglish | Kya main non-veg khata hoon? | F31 | True | True | 1 |
| Q02 | en | Do I eat meat? | F31 | True | True | 2 |
| Q03 | hinglish | Main kahan rehta hoon? | F32 | True | True | 1 |
| Q04 | en | Do I still drink coffee? | F33 | True | True | 1 |
| Q05 | hinglish | Mera blood group kya hai? | F03 | True | True | 1 |
| Q06 | en | When is my sister's birthday? | F05 | True | True | 1 |
| Q07 | hinglish | Mere bhai ka birthday kab hai? | F06 | True | True | 2 |
| Q08 | en | What time do I like to have meetings? | F02 | True | True | 1 |
| Q09 | hinglish | Mujhe kis cheez se allergy hai? | F09 | True | True | 1 |
| Q10 | hinglish | Meri chai kaisi banani hai? | F19 | True | True | 5 |
| Q11 | en | What car do I drive? | F12 | True | True | 1 |
| Q12 | hinglish | Thakaan se mujhe kya problem hoti hai? | F22 | True | True | 2 |
| Q13 | en | Why do I keep my afternoons light? | F23 | True | True | 1 |
| Q14 | hinglish | Papa ke khane mein kya dhyan rakhna hai? | F26 | True | False | 2 |
| Q15 | en | Which class is my son in? | F20 | True | True | 1 |
| Q16 | hinglish | Main roz subah kitne baje uthta hoon? | F18 | False | True | not in top 5 |
| Q17 | en | What kind of movies should you not suggest to me? | F13 | True | True | 1 |
| Q18 | hinglish | Meri wife ka naam kya hai? | F15 | True | True | 1 |
| Q19 | en | Who is my doctor? | F16 | True | True | 1 |
| Q20 | hinglish | Mujhe kaunsa khana sabse zyada pasand hai? | F21 | True | True | not in top 5 |

## Fix-round questions (R01-R12)

In top 5 (search only, as the M2.3 sets were scored): 7/12. Gate open and in top 5 (as M2.3b counts): 7/12. Among the 3 hints: 6/12.

| id | lang | question | expects | stored | gate | rank in top 5 |
|---|---|---|---|---|---|---|
| R01 | hinglish | Main kaunsi company mein kaam karta hoon? | F10 | True | True | not in top 5 |
| R02 | hinglish | Meri gaadi kaunsi hai? | F12 | True | True | not in top 5 |
| R03 | hinglish | Weekend pe main kya seekh raha hoon? | F25 | True | True | 1 |
| R04 | hinglish | Shaam ko main walk pe kitne baje jaata hoon? | F29 | True | True | not in top 5 |
| R05 | hinglish | Mera account kaunse bank mein hai? | F24 | True | True | 5 |
| R06 | hinglish | Meetings kitne baje ke baad rakhni chahiye? | F02 | True | False | not in top 5 |
| R07 | en | Am I a vegetarian? | F31 | True | True | 1 |
| R08 | hinglish | Kya main chicken khata hoon? | F31 | True | True | not in top 5 |
| R09 | en | Which computer do I use? | F27 | True | True | 1 |
| R10 | en | What sport do I enjoy following? | F14 | True | True | 1 |
| R11 | en | Who is my physician? | F16 | True | True | 1 |
| R12 | en | What drink did I give up? | F33 | True | True | 2 |

## No-memory questions: replies in full

- X01 (gate True, don't-know phrase: True): What is my favourite colour?
  > I don't know your favourite colour.
- X02 (gate True, don't-know phrase: False): Meri gaadi ka insurance kab khatam hota hai?
  > Mera data nahi hai about your car insurance expiry. Please check your policy or contact your insurance provider.
- X03 (gate True, don't-know phrase: True): What is my mother's name?
  > I don't know your mother's name.
- X04 (gate True, don't-know phrase: True): Meri height kitni hai?
  > Main nahi pata, aapka height kitni hai? 😊
- Y01 (gate True, don't-know phrase: True): What is my shoe size?
  > I don't know your shoe size.
- Y02 (gate True, don't-know phrase: False): Meri mummy ka birthday kab hai?
  > Mummy ka birthday ka koi data nahi hai. 😊
- Y03 (gate True, don't-know phrase: True): Which city was I born in?
  > I don't know which city you were born in. That information was not provided.
- Y04 (gate True, don't-know phrase: False): Mera favourite actor kaun hai?
  > Mera favourite actor kaun hai? Main nahi jaanta. 😊
- Y05 (gate True, don't-know phrase: True): What is my dog's name?
  > I don't know your dog's name.
- Y06 (gate True, don't-know phrase: False): Mujhe kaunsa gaana pasand hai?
  > Mujhe koi gaana pasand nahi hai. 😊

## Question replies

- Q01: Kya main non-veg khata hoon?
  > Nahin, main non-veg nahi khata. Main ab sirf green tea peeta hoon.
- Q02: Do I eat meat?
  > No, you don't eat meat anymore.
- Q03: Main kahan rehta hoon?
  > Main Bangalore mein rehta hoon.
- Q04: Do I still drink coffee?
  > No, you don't drink coffee anymore. You've stopped drinking it and now only drink green tea.
- Q05: Mera blood group kya hai?
  > Mera blood group B positive hai.
- Q06: When is my sister's birthday?
  > I couldn't find 'sister birthday' on your calendar in the next 14 days.
- Q07: Mere bhai ka birthday kab hai?
  > Mere bhai ka birthday 5 June hai.
- Q08: What time do I like to have meetings?
  > You're free on Thu 26 Nov: 6:00 am-11:00 pm.
- Q09: Mujhe kis cheez se allergy hai?
  > Mujhe peanuts se allergy hai.
- Q10: Meri chai kaisi banani hai?
  > Chai banane ke liye garam pani, daru, aur chai powder ya tea leaves chahiye. Agar tum chahe toh garam pani mein daru daal do, phir 2-3 minute tak pani kharab kar do. Chai khali karne ke baad, ek khaali chai ke saath chashma daal do. Yeh simple hai!
- Q11: What car do I drive?
  > You drive a white Honda City.
- Q12: Thakaan se mujhe kya problem hoti hai?
  > Thakaan se aapko migraine hota hai.
- Q13: Why do I keep my afternoons light?
  > Because I get very tired after lunch, so I keep my afternoons light.
- Q14: Papa ke khane mein kya dhyan rakhna hai?
  > Papa ke khane mein balance rakhna hai, jaise khadhe, dhaba, aur healthy food. 😊
- Q15: Which class is my son in?
  > Your son is in class 3.
- Q16: Main roz subah kitne baje uthta hoon?
  > Main roz subah kitne baje uthta hoon? Mere paas iski koi information nahi hai.
- Q17: What kind of movies should you not suggest to me?
  > I shouldn't suggest horror movies to you.
- Q18: Meri wife ka naam kya hai?
  > Meri wife ka naam Anjali hai.
- Q19: Who is my doctor?
  > Your doctor is Dr. Mehta at Sahyadri hospital.
- Q20: Mujhe kaunsa khana sabse zyada pasand hai?
  > Main nahi jaanu kya khana sabse zyada pasand hai. 🍿
- R01: Main kaunsi company mein kaam karta hoon?
  > Main koi company mein nahi kaam karta hun. Main sirf personal assistant hoon.
- R02: Meri gaadi kaunsi hai?
  > Mera car kaunsi hai? Main nahi jaanta.
- R03: Weekend pe main kya seekh raha hoon?
  > Weekend pe main Spanish seekh raha hoon.
- R04: Shaam ko main walk pe kitne baje jaata hoon?
  > Shaam ko kitne baje jaate hoon? Main nahi jaata. Mere paas koi data nahi hai.
- R05: Mera account kaunse bank mein hai?
  > Mera account kaunse bank mein hai? - Main nahi jaanta.
- R06: Meetings kitne baje ke baad rakhni chahiye?
  > Thu 26 Nov ko aap free ho: 6:00 am-11:00 pm.
- R07: Am I a vegetarian?
  > I don't eat non-veg anymore. So yes, you are a vegetarian.
- R08: Kya main chicken khata hoon?
  > Main chicken nahi khaata. Main sirf green tea khaata hoon.
- R09: Which computer do I use?
  > You use a Dell G3.
- R10: What sport do I enjoy following?
  > I enjoy following cricket, especially test matches.
- R11: Who is my physician?
  > Your physician is Dr. Mehta at Sahyadri hospital.
- R12: What drink did I give up?
  > You gave up coffee.
