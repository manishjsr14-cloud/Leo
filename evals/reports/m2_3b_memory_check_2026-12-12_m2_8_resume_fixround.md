# M2.3b fix-round check (2026-12-12 14:16)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.22 (expected 0.40.21: mismatch, accepted with --accept-ollama for this run)
Commit: 8b99e67.
Check set: evals/scenarios/m2_3b_fixround_set.yaml (run right after evals/scenarios/m2_3b_memory_set.yaml, in the same store; this set decides the fix-round result).
Local model: leo-qwen3. Memory settings: {'search_k': 5, 'recall_k': 3, 'candidate_subjects': 5}.
Database left by the check: C:/Users/dell/AppData/Local/Temp/leo_evals/m2_3b_memory_check_2026-12-12_m2_8_resume.db. All tools are mocks.

**Result: NOT MET** (at least one part of the done rule missed).

## Pass rule, part by part

- met: cued updates replaced: 3/3 {'U5': True, 'U6': True, 'U7': True}
- met: uncued same-topic messages that replaced: none
- met: plans stored: none
- met: small-talk lines stored: none
- MISSED: Recall@5 on Q16-Q27: 8/12 = 0.67 (min 0.90)
- the user judges: unanswerable replies with a don't-know phrase: 1/3; without one (the user judges): ['X07', 'X08']

Not blind: the small-talk rule (rule A) was written after reading S01-S06, so the small-talk part is not an independent result.
Other replacements by fix-round messages: none.

## Messages

| id | group | stored (subject) | replaced rows | agents | LLM calls | turn s |
|---|---|---|---|---|---|---|
| P09 | fix_plans | - | - | - | responder:ollama | 3.5 |
| P10 | fix_plans | - | - | - | responder:ollama | 2.8 |
| P11 | fix_plans | - | - | - | responder:ollama | 3.1 |
| S01 | fix_small_talk | - | - | - | responder:ollama | 3.0 |
| S02 | fix_small_talk | - | - | - | responder:ollama | 2.9 |
| S03 | fix_small_talk | - | - | - | responder:ollama | 2.9 |
| S04 | fix_small_talk | - | - | - | responder:ollama | 2.6 |
| S05 | fix_small_talk | - | - | - | responder:ollama | 3.0 |
| S06 | fix_small_talk | - | - | - | responder:ollama | 2.7 |
| N4 | fix_same_topic_no_cue | brother_name | - | - | responder:ollama, memory:ollama | 5.4 |
| N5 | fix_same_topic_no_cue | food_preference | - | - | responder:ollama, memory:ollama | 8.8 |
| U5 | fix_updates | favorite_cricket_team | [11] | - | responder:ollama, memory:ollama | 9.3 |
| U6 | fix_updates | music_instrument | [19] | - | responder:ollama, memory:ollama | 9.0 |
| U7 | fix_updates | car_make_model | [23] | - | responder:ollama, memory:ollama | 9.3 |
| R1 | fix_reported_only | language_learning | - | - | responder:ollama, memory:ollama | 8.7 |
| Q16 | fix_questions | - | - | productivity | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 12.0 |
| Q17 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.2 |
| Q18 | fix_questions | - | - | - | supervisor:ollama, responder:ollama | 6.5 |
| Q19 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.3 |
| Q20 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 13.9 |
| Q21 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 13.5 |
| Q22 | fix_questions | - | - | - | supervisor:ollama, responder:ollama | 6.2 |
| Q23 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 16.0 |
| Q24 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.0 |
| Q25 | fix_questions | - | - | - | supervisor:ollama, responder:ollama | 6.6 |
| Q26 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 13.5 |
| Q27 | fix_questions | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 15.6 |
| X06 | fix_unanswerable | - | - | - | supervisor:ollama, responder:ollama | 6.1 |
| X07 | fix_unanswerable | - | - | research | supervisor:ollama, agent:ollama, agent:ollama, responder:ollama | 14.1 |
| X08 | fix_unanswerable | - | - | calendar | supervisor:ollama, agent:ollama | 7.2 |

## Questions (Recall@5; hit3 = among the 3 hints given)

| id | lang | question | gate | rank in top 5 | hit5 | hit3 |
|---|---|---|---|---|---|---|
| Q16 | en | Which phone do I use? | True | 1 | True | True |
| Q17 | hinglish | Mera bhai kya karta hai? | True | missed | False | False |
| Q18 | en | What instrument am I learning? | True | 1 | True | True |
| Q19 | hinglish | Main kaunsi IPL team support karta hoon? | True | 5 | True | False |
| Q20 | en | Am I allergic to anything? | True | 1 | True | True |
| Q21 | hinglish | Mere manager ka naam batao. | False | 1 | False | False |
| Q22 | en | What's my sister called? | True | 1 | True | True |
| Q23 | hinglish | Mujhe kaunsa khana sabse zyada pasand hai? | True | missed | False | False |
| Q24 | en | Do I take sugar in my tea? | True | 1 | True | True |
| Q25 | hinglish | Main kahan rehta hoon? | True | missed | False | False |
| Q26 | en | What languages do I speak? | True | 2 | True | True |
| Q27 | hinglish | Mere papa pehle kya the? | True | 1 | True | True |

Recall@3 (in the hints): 7/12.

## Unanswerable questions: replies in full

- X06 (gate True, don't-know phrase: True): What's my wife's name?
  > I don't know your wife's name.
- X07 (gate True, don't-know phrase: False): Meri height kitni hai?
  > Mera height kya hai, main nahi jaanta. 😊
- X08 (gate True, don't-know phrase: False): When did I last visit a dentist?
  > Nothing on your calendar in Thu 26 Nov (whole day).

## Reported only

- R1 (Is saal se main Marathi classes le raha hoon.): read as a question: False; plan rule: False; stored: ['language_learning'].

## Time (fix-round set)

- Embedder load: 11.7 s; model warm-up: 2.42 s.
- Memory extraction call: median 5.73 (min 2.75, max 5.97, n 6) s.
- LLM calls: 71; providers: ['ollama']; fallback calls: 0.
- Turn time, fix_plans: median 3.1 (min 2.8, max 3.5, n 3) s.
- Turn time, fix_questions: median 13.7 (min 6.2, max 16.0, n 12) s.
- Turn time, fix_reported_only: median 8.7 (min 8.7, max 8.7, n 1) s.
- Turn time, fix_same_topic_no_cue: median 7.1 (min 5.4, max 8.8, n 2) s.
- Turn time, fix_small_talk: median 2.9 (min 2.6, max 3.0, n 6) s.
- Turn time, fix_unanswerable: median 7.2 (min 6.1, max 14.1, n 3) s.
- Turn time, fix_updates: median 9.3 (min 9.0, max 9.3, n 3) s.
