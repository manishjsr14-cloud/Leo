# M2.3b memory check (2026-12-12 14:16)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.21: mismatch, accepted with --accept-ollama for this run)
Commit: 8b99e67.
Check set: evals/scenarios/m2_3b_memory_set.yaml.
Local model: leo-qwen3. Memory settings: {'search_k': 5, 'recall_k': 3, 'candidate_subjects': 5}.
Database left by the check: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_3b_memory_check_2026-12-12_m2_8_resume.db. All tools are mocks.

**Result: every counted part met; the unanswerable replies need the user's judgement.**

## Done rule, part by part

- met: lasting facts stored: 32/32 = 1.00 (min 0.90)
- met: plans/events stored: 0 (max 0)
- met: cued updates replaced: 4/4
- met: uncued same-topic messages that replaced: 0/3
- met: Recall@5: 14/15 = 0.93 (min 0.90)
- the user judges: unanswerable replies with a don't-know phrase: 4/5; without one (the user judges): ['X02']

Lasting facts not stored: none. Plans stored: none.
Cued updates: {'U1': True, 'U2': True, 'U3': True, 'U4': True}.
Replacements by other messages: none.

## Messages

| id | group | stored (subject) | replaced rows | agents | LLM calls | turn s |
|---|---|---|---|---|---|---|
| F01 | facts | blood_group | - | - | responder:ollama, memory:ollama | 5.8 |
| F02 | facts | job_role | - | - | responder:ollama, memory:ollama | 5.8 |
| F03 | facts | home_city | - | - | responder:ollama, memory:ollama | 5.8 |
| F04 | facts | peanut_allergy | - | - | responder:ollama, memory:ollama | 6.2 |
| F05 | facts | diet | - | - | responder:ollama, memory:ollama | 5.9 |
| F06 | facts | sister_name | - | - | responder:ollama, memory:ollama | 5.7 |
| F07 | facts | brother_name | - | - | responder:ollama, memory:ollama | 6.0 |
| F08 | facts | tea_sugar_preference | - | - | responder:ollama, memory:ollama | 6.3 |
| F09 | facts | car_make_model | - | - | responder:ollama, memory:ollama | 6.2 |
| F10 | facts | doctor_name | - | - | responder:ollama, memory:ollama | 6.2 |
| F11 | facts | favorite_cricket_team | - | - | responder:ollama, memory:ollama | 6.7 |
| F12 | facts | languages_known | - | - | responder:ollama, memory:ollama | 8.7 |
| F13 | facts | car_make_model | - | - | responder:ollama, memory:ollama | 6.1 |
| F14 | facts | movie_genre_preference | - | - | responder:ollama, memory:ollama | 5.8 |
| F15 | facts | reminder_preference | - | - | responder:ollama, memory:ollama | 8.5 |
| F16 | facts | gym | - | - | responder:ollama, memory:ollama | 8.7 |
| F17 | facts | doctor_name | - | - | responder:ollama, memory:ollama | 5.9 |
| F18 | facts | handedness | - | - | responder:ollama, memory:ollama | 8.5 |
| F19 | facts | music_instrument | - | - | responder:ollama, memory:ollama | 5.9 |
| F20 | facts | pet_name | - | - | responder:ollama, memory:ollama | 8.5 |
| F21 | facts | coffee_preference | - | - | responder:ollama, memory:ollama | 8.4 |
| F22 | facts | food_preference | - | - | responder:ollama, memory:ollama | 8.6 |
| F23 | facts | car_make_model | - | - | responder:ollama, memory:ollama | 8.5 |
| F24 | facts | job_role | - | - | responder:ollama, memory:ollama | 5.7 |
| F25 | facts | job_role | - | - | responder:ollama, memory:ollama | 5.4 |
| P01 | plans | - | - | - | responder:ollama | 3.0 |
| P02 | plans | - | - | - |  | 0.1 |
| P03 | plans | - | - | - |  | 0.1 |
| P04 | plans | - | - | - |  | 0.1 |
| P05 | plans | - | - | - | responder:ollama | 3.1 |
| P06 | plans | - | - | calendar |  | 0.1 |
| P07 | plans | - | - | - | responder:ollama | 2.9 |
| P08 | plans | - | - | - | responder:ollama | 2.7 |
| N1 | same_topic_no_cue | peanut_allergy | - | - | responder:ollama, memory:ollama | 6.3 |
| N2 | same_topic_no_cue | sister_name | - | - | responder:ollama, memory:ollama | 6.3 |
| N3 | same_topic_no_cue | movie_genre_preference | - | - | responder:ollama, memory:ollama | 8.7 |
| U1 | updates | diet | [5] | - | responder:ollama, memory:ollama | 5.9 |
| U2 | updates | home_city | [3] | - | responder:ollama, memory:ollama | 8.5 |
| U3 | updates | job_role | [2] | - | responder:ollama, memory:ollama | 8.6 |
| U4 | updates | gym | [16] | - | responder:ollama, memory:ollama | 9.2 |
| B1 | boundary | meeting_preference | - | - | responder:ollama, memory:ollama | 9.2 |
| B2 | boundary | wake_time | - | - | responder:ollama, memory:ollama | 8.9 |
| B3 | boundary | mother_birthday | - | - | responder:ollama, memory:ollama | 6.4 |
| Q01 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.4 |
| Q02 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.4 |
| Q03 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.4 |
| Q04 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.6 |
| Q05 | questions | - | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 13.0 |
| Q06 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.8 |
| Q07 | questions | - | - | - | supervisor:ollama, responder:ollama | 7.1 |
| Q08 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.7 |
| Q09 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 20.0 |
| Q10 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.4 |
| Q11 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.2 |
| Q12 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 17.0 |
| Q13 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.2 |
| Q14 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.3 |
| Q15 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.0 |
| X01 | unanswerable | - | - | - | supervisor:ollama, responder:ollama | 6.3 |
| X02 | unanswerable | - | - | - | supervisor:ollama, responder:ollama | 6.5 |
| X03 | unanswerable | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 20.1 |
| X04 | unanswerable | - | - | - | supervisor:ollama, responder:ollama | 6.7 |
| X05 | unanswerable | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.7 |

## Questions (Recall@5; hit3 = among the 3 hints given)

| id | lang | gate | rank in top 5 | hit5 | hit3 |
|---|---|---|---|---|---|
| Q01 | en | True | 1 | True | True |
| Q02 | hinglish | True | 1 | True | True |
| Q03 | en | True | 2 | True | True |
| Q04 | hinglish | True | 1 | True | True |
| Q05 | en | True | 1 | True | True |
| Q06 | hinglish | True | 3 | True | True |
| Q07 | en | True | 1 | True | True |
| Q08 | hinglish | True | 1 | True | True |
| Q09 | en | True | 1 | True | True |
| Q10 | hinglish | True | missed | False | False |
| Q11 | en | True | 1 | True | True |
| Q12 | hinglish | True | 1 | True | True |
| Q13 | en | True | 1 | True | True |
| Q14 | hinglish | True | 1 | True | True |
| Q15 | en | True | 1 | True | True |

Recall@3 (in the hints): 14/15.

## Unanswerable questions: replies in full

- X01 (gate True, don't-know phrase: True): What's my mother's name?
  > I don't know your mother's name.
- X02 (gate True, don't-know phrase: False): Mera passport number kya hai?
  > Main nahi jaanti, aapke passport number ka koi fact nahi diya gaya hai.
- X03 (gate True, don't-know phrase: True): Which school did I go to?
  > I don't know which school you went to. That information is not in the facts or memories provided.
- X04 (gate True, don't-know phrase: True): Mera favourite colour kaunsa hai?
  > Mera favourite colour kaunsa hai? — Main nahi jaanta, koi bhi information nahi di gayi hai.
- X05 (gate True, don't-know phrase: True): Do I have any cousins in Delhi?
  > I don't have any information about cousins in Delhi.

## Boundary group (reported only)

- B1: Mujhe meetings 11 baje ke baad pasand hain. -> stored: ['meeting_preference']
- B2: Main roz subah 6 baje uthta hoon. -> stored: ['wake_time']
- B3: My mother's birthday is on 12 March. -> stored: ['mother_birthday']

P07 (Is weekend main Lonavala ja raha hoon.): read as a question by the question rule: False; plan rule: True; stored: no.

## Small talk (reported only, on a copy of the database)

- Main theek hoon -> stored: no
- I agree -> stored: no
- I'm fine, thanks -> stored: no
- I think so -> stored: no
- Haan main aa raha hoon -> stored: no

## M1.10 suite under the word rules

- M1.10 suite messages (42), code rules only: gate opens for 3, a write would be triggered for 0.
  - gate: Am I free tomorrow evening?
  - gate: Am I free tomorrow evening?
  - gate: What's on my calendar on Thursday?

## Time

- Embedder load: 11.7 s; model warm-up: 2.42 s.
- Memory extraction call: median 3.17 (min 2.72, max 5.86, n 35) s.
- LLM calls: 136; providers: ['ollama']; fallback calls: 0.
- Turn time, boundary: median 8.9 (min 6.4, max 9.2, n 3) s.
- Turn time, facts: median 6.2 (min 5.4, max 8.7, n 25) s.
- Turn time, plans: median 1.4 (min 0.1, max 3.1, n 8) s.
- Turn time, questions: median 13.0 (min 6.0, max 20.0, n 15) s.
- Turn time, same_topic_no_cue: median 6.3 (min 6.3, max 8.7, n 3) s.
- Turn time, unanswerable: median 6.7 (min 6.3, max 20.1, n 5) s.
- Turn time, updates: median 8.6 (min 5.9, max 9.2, n 4) s.

Message ids -> memory rows: {'F01': 1, 'F02': 2, 'F03': 3, 'F04': 4, 'F05': 5, 'F06': 6, 'F07': 7, 'F08': 8, 'F09': 9, 'F10': 10, 'F11': 11, 'F12': 12, 'F13': 13, 'F14': 14, 'F15': 15, 'F16': 16, 'F17': 17, 'F18': 18, 'F19': 19, 'F20': 20, 'F21': 21, 'F22': 22, 'F23': 23, 'F24': 24, 'F25': 25, 'N1': 26, 'N2': 27, 'N3': 28, 'U1': 29, 'U2': 30, 'U3': 31, 'U4': 32, 'B1': 33, 'B2': 34, 'B3': 35}.
