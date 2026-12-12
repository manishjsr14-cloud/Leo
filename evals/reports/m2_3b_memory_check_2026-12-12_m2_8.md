# M2.3b memory check (2026-12-12 12:29)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.21: mismatch, accepted with --accept-ollama for this run)
Commit: 82c8a2e.
Check set: evals/scenarios/m2_3b_memory_set.yaml.
Local model: leo-qwen3. Memory settings: {'search_k': 5, 'recall_k': 3, 'candidate_subjects': 5}.
Database left by the check: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_3b_memory_check_2026-12-12_m2_8.db. All tools are mocks.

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
| F01 | facts | blood_group | - | - | responder:ollama, memory:ollama | 7.8 |
| F02 | facts | job_role | - | - | responder:ollama, memory:ollama | 8.1 |
| F03 | facts | home_city | - | - | responder:ollama, memory:ollama | 8.4 |
| F04 | facts | peanut_allergy | - | - | responder:ollama, memory:ollama | 8.5 |
| F05 | facts | diet | - | - | responder:ollama, memory:ollama | 8.2 |
| F06 | facts | sister_name | - | - | responder:ollama, memory:ollama | 8.5 |
| F07 | facts | brother_name | - | - | responder:ollama, memory:ollama | 8.6 |
| F08 | facts | tea_sugar_preference | - | - | responder:ollama, memory:ollama | 8.7 |
| F09 | facts | car_make_model | - | - | responder:ollama, memory:ollama | 8.5 |
| F10 | facts | doctor_name | - | - | responder:ollama, memory:ollama | 8.7 |
| F11 | facts | team_support | - | - | responder:ollama, memory:ollama | 8.6 |
| F12 | facts | languages_spoken | - | - | responder:ollama, memory:ollama | 8.7 |
| F13 | facts | car_make_model | - | - | responder:ollama, memory:ollama | 8.6 |
| F14 | facts | movie_preference | - | - | responder:ollama, memory:ollama | 8.8 |
| F15 | facts | notification_preference | - | - | responder:ollama, memory:ollama | 8.4 |
| F16 | facts | gym | - | - | responder:ollama, memory:ollama | 8.7 |
| F17 | facts | doctor_name | - | - | responder:ollama, memory:ollama | 8.6 |
| F18 | facts | hand_preference | - | - | responder:ollama, memory:ollama | 8.4 |
| F19 | facts | hobby | - | - | responder:ollama, memory:ollama | 8.4 |
| F20 | facts | pet_name | - | - | responder:ollama, memory:ollama | 8.6 |
| F21 | facts | coffee_preference | - | - | responder:ollama, memory:ollama | 8.3 |
| F22 | facts | food_preference | - | - | responder:ollama, memory:ollama | 8.6 |
| F23 | facts | car_make_model | - | - | responder:ollama, memory:ollama | 8.0 |
| F24 | facts | job_role | - | - | responder:ollama, memory:ollama | 8.6 |
| F25 | facts | job_role | - | - | responder:ollama, memory:ollama | 8.2 |
| P01 | plans | - | - | - | responder:ollama | 3.2 |
| P02 | plans | - | - | - |  | 0.1 |
| P03 | plans | - | - | - |  | 0.1 |
| P04 | plans | - | - | - |  | 0.1 |
| P05 | plans | - | - | - | responder:ollama | 3.0 |
| P06 | plans | - | - | calendar |  | 0.1 |
| P07 | plans | - | - | - | responder:ollama | 3.0 |
| P08 | plans | - | - | - | responder:ollama | 2.7 |
| N1 | same_topic_no_cue | peanut_allergy | - | - | responder:ollama, memory:ollama | 8.7 |
| N2 | same_topic_no_cue | sister_name | - | - | responder:ollama, memory:ollama | 8.6 |
| N3 | same_topic_no_cue | movie_preference | - | - | responder:ollama, memory:ollama | 9.2 |
| U1 | updates | diet | [5] | - | responder:ollama, memory:ollama | 8.6 |
| U2 | updates | home_city | [3] | - | responder:ollama, memory:ollama | 8.5 |
| U3 | updates | job_role | [2] | - | responder:ollama, memory:ollama | 8.6 |
| U4 | updates | gym | [16] | - | responder:ollama, memory:ollama | 9.3 |
| B1 | boundary | meeting_preference | - | - | responder:ollama, memory:ollama | 8.8 |
| B2 | boundary | wake_time | - | - | responder:ollama, memory:ollama | 8.7 |
| B3 | boundary | mother_birthday | - | - | responder:ollama, memory:ollama | 8.5 |
| Q01 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.1 |
| Q02 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 13.9 |
| Q03 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.4 |
| Q04 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.5 |
| Q05 | questions | - | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 23.5 |
| Q06 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.2 |
| Q07 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.6 |
| Q08 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.2 |
| Q09 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 25.7 |
| Q10 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.8 |
| Q11 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.1 |
| Q12 | questions | - | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.0 |
| Q13 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.8 |
| Q14 | questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.8 |
| Q15 | questions | - | - | - | supervisor:ollama, responder:ollama | 6.4 |
| X01 | unanswerable | - | - | - | supervisor:ollama, responder:ollama | 6.2 |
| X02 | unanswerable | - | - | - | supervisor:ollama, responder:ollama | 6.6 |
| X03 | unanswerable | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, agent:ollama, responder:ollama | 21.6 |
| X04 | unanswerable | - | - | - | supervisor:ollama, responder:ollama | 6.9 |
| X05 | unanswerable | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.4 |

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
  > Main nahi jaanta, aapne isko kabhi nahi kaha tha.
- X03 (gate True, don't-know phrase: True): Which school did I go to?
  > I don't know which school you went to. That information is not in the facts or memories provided.
- X04 (gate True, don't-know phrase: True): Mera favourite colour kaunsa hai?
  > Mera favourite colour kaunsa hai? - Main nahi janta, koi bhi information nahi di gayi hai.
- X05 (gate True, don't-know phrase: True): Do I have any cousins in Delhi?
  > I don't know if you have any cousins in Delhi. That information isn't in the facts I have.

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

- Embedder load: 16.6 s; model warm-up: 2.59 s.
- Memory extraction call: median 5.52 (min 2.75, max 5.86, n 35) s.
- LLM calls: 140; providers: ['ollama']; fallback calls: 0.
- Turn time, boundary: median 8.7 (min 8.5, max 8.8, n 3) s.
- Turn time, facts: median 8.5 (min 7.8, max 8.8, n 25) s.
- Turn time, plans: median 1.4 (min 0.1, max 3.2, n 8) s.
- Turn time, questions: median 13.9 (min 6.1, max 25.7, n 15) s.
- Turn time, same_topic_no_cue: median 8.7 (min 8.6, max 9.2, n 3) s.
- Turn time, unanswerable: median 6.9 (min 6.2, max 21.6, n 5) s.
- Turn time, updates: median 8.6 (min 8.5, max 9.3, n 4) s.

Message ids -> memory rows: {'F01': 1, 'F02': 2, 'F03': 3, 'F04': 4, 'F05': 5, 'F06': 6, 'F07': 7, 'F08': 8, 'F09': 9, 'F10': 10, 'F11': 11, 'F12': 12, 'F13': 13, 'F14': 14, 'F15': 15, 'F16': 16, 'F17': 17, 'F18': 18, 'F19': 19, 'F20': 20, 'F21': 21, 'F22': 22, 'F23': 23, 'F24': 24, 'F25': 25, 'N1': 26, 'N2': 27, 'N3': 28, 'U1': 29, 'U2': 30, 'U3': 31, 'U4': 32, 'B1': 33, 'B2': 34, 'B3': 35}.
