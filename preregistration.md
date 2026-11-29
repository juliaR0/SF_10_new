# Preregistration: Bilingual Agrammatism Simulated Patient

**Author:** Julia Rodrigues Angrisano
**Version:** 1.1 (amends v1.0 before any toy language 2.0 test; v1.1 commit = this file's latest commit on GitHub; changes marked [v1.1], reasons in Section 8)
**Date written:** 2026-11-27 (v1.0); 2026-11-28 (v1.1)
**Commit hash at freeze:** 83acca0f11078a988624dbe025e85198ee0906a8 (v1.0)
**AI assistance:** the template for this document was drafted with Claude (Anthropic); all predictions, thresholds and decisions are mine. Prompts are in my AI log.

## 1. Purpose

This document lists, before building toy language 2.0 and before running any test battery on it, what I expect the model to do and how I will decide whether it did successfully. It exists so that I can't (even accidentally) adjust the language, the damage or the scoring until the results look the way I want.

## 2. Research questions

- **Research Question 1 (agrammatism):** Does damaging the grammar path of the Bilingual Dual-path model produce the error patterns of agrammatic aphasia, in both Spanish and English?
- **Research Question 2 (transfer):** When therapy is given in one language, does the other language also improve, and does it depend on whether a sentence structure is shared by both languages?
- **Research Question 3 (patients):** Do twins built from real patient language histories (LEX-BADAT) differ in a way that changes which therapy language is predicted to help most?

_These questions are meant to optimize therapy transfer prediction for Spanish-English bilinguals with Broca's aphasia. To do so, it is required that the model realistically, generally simulates healthy individuals and aphasic individuals._

## 3. Predictions

**Confirmatory** = I commit to this prediction and a pass/fail rule now. **Exploratory** = I'll look at it and report it, but it can't pass or fail.

Measures: 
- strict score **[v1.1]**: a sentence is strictly correct only if the twin produces the target's tokens **in the target's order** (exact match), with one allowed difference: in Spanish, a sentence-initial *él / ella* is removed from both the produced and the target sentence before comparing (pro-drop is not an error). Any token from the other language makes the sentence incorrect. The v1.0 strict score (right meaning and no other-language words) is reported as a second column. This definition is used everywhere this document says "strict" (A1, screening, damage calibration, testability); thresholds are unchanged.
- error categories from prototype 2.2 (switch, structure, tense/aux, wrong word, article, agreement); on TL2.0, sub-types are added as an extra, exploratory column (structure: subject omission, role reversal, structure swap; tense/aux and agreement: ending omission vs substitution; agreement: number, gender) **[v1.1]**
- sham-adjusted gain (therapy gain minus the same twin's sham gain)
- 95% intervals across twins.

### A. Healthy twins (3a)

| ID | Prediction | Measure | Pass rule | Type |
|---|---|---|---|---|
| A1 | Healthy twins are near ceiling in their dominant language on every test-battery section | strict % per section | ≥ 85% on every section | Confirmatory |
| A2 | The weaker language is weaker in proportion to the patient's exposure | strict % in the non-dominant language vs pre-stroke use | the twin with more L2 exposure scores higher in L2 | Confirmatory |
| A3 | Healthy twins rarely switch languages in single-language test mode | switch % | ≤ 5% | Confirmatory |

### B. Aphasic twins (3b)

| ID | Prediction | Measure | Pass rule | Type |
|---|---|---|---|---|
| B1 | **Argument-structure effect:** more arguments = more errors | strict % for 1, 2, 3-argument sentences | 1-arg > 2-arg > 3-arg in both languages, interval for (1-arg − 3-arg) above 0 | Confirmatory |
| B2 | **Canonicity effect:** passives are harder than actives | agrammatism ratio = passive ÷ active accuracy | ratio < 1, interval below 1 | Confirmatory (2.0 only; 1.0 has no passives) |
| B3 | **Grammar, not words:** grammar-path damage raises structure + tense/aux + article + agreement errors more than wrong-word errors | change from healthy, in points | grammar errors rise ≥ 10 points more than wrong-word errors | Confirmatory |
| B4 | **Double dissociation:** meaning-path damage gives the opposite pattern (mostly wrong words) | same as B3, meaning-path lesion | wrong-word errors rise more than grammar errors | Confirmatory |
| B5 | **Chen pattern 1:** more errors in the non-dominant language | error % per language | non-dominant > dominant for each patient | Confirmatory |
| B6 | **Chen pattern 2:** error-type mix is similar in both languages | proportions of covered error types | same top-2 error types in both languages | Confirmatory |
| B7 | **Chen pattern 3:** switches go mostly into the dominant language | direction of switches | > 50% into the dominant language | Confirmatory |
| B8 | Tense errors are more common than agreement errors | tense/aux vs agreement % | — | Exploratory (Tree Pruning idea; not yet verified in the literature) |
| B9 | English drops endings more; Spanish swaps them more | omission vs substitution share | — | Exploratory |


### C. Therapy (3c)

| ID | Prediction | Measure | Pass rule | Type |
|---|---|---|---|---|
| C1 | Therapy helps the trained language more than sham | sham-adjusted gain, trained language | interval above 0 | Confirmatory |
| C2 | **Hidden transfer (2.2 Finding 2):** with single-language testing, the untrained language's structure errors fall more than with sham | sham-adjusted change in structure errors, untrained language | interval below 0 (fewer errors) | Confirmatory |
| C3 | Transfer is larger for structures shared by both languages than for language-specific ones | C2 measure, shared vs specific structures (on TL2.0: prepositional dative = shared, double object / clitic doubling = language-specific) **[v1.1]** | shared > specific, interval of the difference above 0 | Confirmatory |
| C4 | Adding 20% maintenance sentences in the other language reduces forgetting | forgetting with vs without maintenance | less forgetting with maintenance; interval of the difference above 0 | Confirmatory |
| C5 | Training complex sentences improves simpler ones (CATE) | sham-adjusted gain on untrained simpler structures | — | Exploratory (later) |

## 4. Methods frozen before testing

| Item | Frozen value |
|---|---|
| Toy language version | toylang/TL2.0e as committed in 71f2d532a1271715a660d16048fd865cbd38c9e4; git tag toylang-v2.0 on that commit — before the full battery runs. **[v1.1]** The frozen language is `toylang/TL2.0e`: five sentence types (intransitive, active transitive, passive, prepositional dative (shared), language-specific dative (English double object / Spanish clitic doubling)); six tense × aspect forms with separate ending tokens (passives in simple present and past only); Spanish pro-drop (30% overt subject pronouns); plurals and subject–verb agreement; **no copular sentences** (see Section 8). Training: 6,400 sentences per twin, each sentence type 20%. Test battery: one fixed battery, 1,520 items per language (3,040 total), the same for every twin, with no same-language overlap with any training set. Battery sections: arguments (1 / 2 / 3), canonicity (active vs passive), tense (six forms), agreement (singular vs plural), transfer (shared vs specific dative) |
| Dominant language | the language with the higher pre-stroke use (LEX-BADAT LUQ); if tied, the first-acquired language (L1) |
| Lesion site and method | random seeded zeroing of hidden → pred_compress weights (grammar); random seeded zeroing of hidden → pred_role weights (meaning control) |
| Damage calibration | **only** the overall strict score (scored in single-language mode) is used: each twin's damage = the level whose accuracy is closest to 60% of its healthy accuracy; levels [0, .2, .3, .4, .5, .6, .65, .7, .75, .8] |
| Twins | N per patient (N comes from the twins-needed formula (M = 5 points) using the sham-adjusted spread from 2.0-small, capped at 20 per patient for compute, and decided before the full battery runs); hidden/compress sizes sampled in 76-84 hidden, 52-60 compress; seeds 1 to N. **[v1.1]** Each twin is trained with the model's randomization on and seeded by its number (`--hidden 80 --hidden-dev 4 --compress 56 --compress-dev 4 --fw 15 --fw-dev 0`; fixed weight 15, not varied), one CPU thread, and the TPU plugin switched off (`TORCH_DEVICE_BACKEND_AUTOLOAD=0`, `PJRT_DEVICE=CPU`). Verified before testing: two runs of the same seed gave identical sizes and 100% identical outputs |
| Screening rule | a healthy twin is dropped if its dominant-language strict score is below 70% and if more than a third of twins are dropped, the screening rule itself is reported as a problem; every dropped twin is reported |
| Test mode | single-language (only the target language active) for all battery and therapy tests; `--cs` results reported separately |
| Scoring | strict score **(exact match, Section 3) [v1.1]**; 2.2 error categories; **Spanish subject omission (pro-drop) is not an error** |
| Statistics | 95% intervals across twins now; mixed-effects models (twins and sentences as random effects) in prototype 5 |
| Therapy | 5 sessions, learning rate 0.02, --nodlr; options EN, ES, MIXED, SHAM, EN + maintenance, ES + maintenance; every option the same size. **[v1.1]** On TL2.0, therapy items are the ditransitive sentences (both dative types) in the trained language(s); SHAM uses intransitive sentences; **no therapy sentence shares a meaning with any battery item, in either language**. This therapy is the **therapy baseline**. An improved therapy will be developed later on separate development twins, frozen and preregistered as v1.2, and tested once on held-out twins |

## 5. Decision rules

- A confirmatory prediction **passes** only if its pass rule is met; otherwise it **fails** or is **inconclusive** (interval too wide to decide). All three outcomes get reported.
- Gate 3a must pass (A1–A3) before 3b results are interpreted; gate 3b (B1–B4) before 3c.
- If a gate fails: 
    - 3a fails → fix training (more epochs or a larger hidden layer) as a logged deviation, then retest 3a before 3b.
    - 3b fails → report it as the result, then try grammar_B as a logged, exploratory follow-up.
    - 3c fails → report it as the result ("the model shows no transfer"); it's still a finding.
- A language is testable for B and C predictions only if the healthy twin's strict score in it is at least 50%. Untestable languages are reported as untestable, not as failures.

## 6. Anti-tampering rules

1. This file is committed to GitHub before toy language 2.0 is tested; the commit hash goes at the top.
2. After seeing battery results, the toy language, lesion method, calibration rule and scoring rules can't change unless logged as a deviation (Section 8) and every affected test is rerun and both versions are reported.
3. Every run is reported, including failures and dropped twins (no cherry-picking).
4. Exploratory results are labeled exploratory everywhere (lab notebook, board, write-up).

## 7. Testing schedule

| Stage | Which predictions can be tested | Why limited |
|---|---|---|
| Toy language 1.0, existing 2.1 twins (baseline) | B1 (partly: arguments, no passives), B3, B4, B5, B6 (partly), B7 | no passives, few tense forms, tiny test sets |
| Toy language 2.0, small (a few twins) = **round 1 [v1.1]** | all of A and B; **C with the baseline therapy [v1.1]** | small samples, so intervals are wide; round 1's sham-adjusted spread sets N |
| Toy language 2.0, full (thousands of sentences, full twin population) = **round 2 [v1.1]** | all of A, B, C | — **[v1.1]** whether round 2 also runs the baseline therapy is decided after round 1 from run time only, not from round-1 therapy results, and logged in Section 8 before round 2 runs |

## 8. Deviations log

| Date | What changed | Why | Which tests were rerun | Commit |
|---|---|---|---|---|
| 2026-11-28 | Strict score = exact match + Spanish pro-drop rule (v1.0: right meaning and no other-language words); v1.0 strict kept as a second column | The repo's meaning check ignores word order, so a role-reversed passive (*the girl was pushed by the chair* for *the chair was pushed by the girl*), the exact error B2 looks for, would count as correct | None: no TL2.0 test had run. TL1.0 baseline unaffected (0.5% of strictly correct sentences differ) | v1.1 |
| 2026-11-28 | Copular sentences removed from toy language 2.0 (moved to TL3.0) | Healthy twins learned copulars at stages a–b but stayed at chance (2.5–11%) once the language had all its structures; a 12-twin experiment with a rule set in advance (more copular input; gender information in the message) found no fix that kept every other sentence type ≥ 95%; no preregistered prediction uses copulars | None: quick checks of the language only, not preregistered tests | v1.1 |
| 2026-11-28 | Twins trained with seeded randomization (sizes 76–84 / 52–60 by seed, as v1.0 specified) and the TPU plugin off | With `--norandomization`, the model never applies the seed to the starting weights, so twins were not re-runnable; with seeding on, parallel runs crashed on a TPU lock. Both fixed and verified (identical outputs for the same seed) before any TL2.0 test | None | v1.1 |
| 2026-11-28 | Therapy items and the battery-overlap rule specified for TL2.0; v1.0 therapy named the therapy baseline; improved therapy deferred to v1.2 (develop on separate twins, test on held-out twins) | v1.0 described therapy items for TL1.0 only; the overlap rule keeps transfer from being item memory; separating development and test twins prevents fitting the therapy to the reported twins | None: no therapy had run on TL2.0 | v1.1 |
| 2026-11-28 | Limitation noted for the TL1.0 baseline | Bravo.1 trained each patient's 3 twins in one run with `--norandomization`, so they most likely started from identical weights and differed only in their training sentences | Not rerun; reported as a limitation | — |
| 2026-11-29 | Round 2 decisions, made before any round-2 run and locked at 1:49 am, before any aphasic- or therapy-gate verdict was seen: N = 20 twins per patient for both patients; testability = the patient's mean healthy strict score ≥ 50%; verdicts PASS / FAIL only if the whole 95% interval meets / misses the pass rule, otherwise INCONCLUSIVE; baseline therapy off in round 2 | N: the twins-needed formula n = (2·SD/5)² on round 1's sham-adjusted spread gave more than 20 for the largest measure, so the cap applies (`analysis/step7/n_needed_round1.csv`). Therapy: expected run time ≈ 140 min (46.8 min for round 1's 10 twins, × 3 for 30 new twins) was over the 60-min limit set in advance (v1.1 rule: run time only); round 1's therapy results (5 twins per patient) are the therapy baseline | None: round 2 not yet run | (this commit) |
| 2026-11-29 | Maintenance arms specified: EN_MAINT / ES_MAINT = the first 80% of the EN / ES therapy items + 20% non-dative sentences (intransitive, transitive, passive) in the other language | v1.0 / v1.1 said "20% maintenance sentences in the other language" without sentence types; other-language datives would make the arm an 80/20 mixed therapy and partly train the untrained language (muddying C2); non-dative sentences keep the other language in use on the structures forgetting is measured on | None: decided before any therapy run | (this commit) |
| 2026-11-29 | Therapy arm size rule: every arm has n sentences, n = the smallest of (English datives, Spanish datives, 2 × English intransitives, 2 × Spanish intransitives) left after removing battery meanings | With n set by datives only, SHAM (half English, half Spanish intransitives) came out 4–37 sentences short for 4 twins, breaking "every option the same size"; caught by the notebook's check before any therapy result existed; started runs were deleted and rerun | Round-1 therapy runs (all 60), rerun with the fixed sets before any therapy result was seen | (this commit) |

## 9. Results summary (filled in after testing)

| ID | 1.0 baseline | 2.0 small | 2.0 full |
|---|---|---|---|
| A1 | Not testable on TL1.0 (no battery sections) | | |
| A2 | Exploratory on TL1.0 | | |
| A3 | Exploratory: healthy twins switched 0.0% in every language | | |
| B1 | **FAIL** (3 of 3 testable cases): ditransitives worst (13–43%), but transitives scored higher than intransitives every time | | |
| B2 | Not testable on TL1.0 (no passives) | | |
| B3 | **PASS** (3 of 3): P14 es +36.1 [31.9, 40.4]; P77 en +22.4 [21.0, 23.7]; P77 es +53.2 [43.1, 63.2] | | |
| B4 | **PASS** (3 of 3): 31.3 [3.3, 59.3]; 21.4 [−5.2, 48.1]; 30.2 [2.2, 58.1] | | |
| B5 | **PASS** for P77 (weak): 29.4 [−12.1, 70.9]; P14 untestable (English healthy strict ≈ 9% < 50%) [v1.1: TL1.0 baseline = Mission 2 Step 4, clinical mode, 2 patients × 3 twins, `analysis/prereg_results_TL1.0.csv`] | | |
| B6 | **PASS** for P77 (top 2 in both languages: structure, switch); P14 untestable | | |
| B7 | P77 **PASS** (50.7% of 136 switches); P14 **FAIL** (48.0% of 50); both near chance | | |
| B8 | Exploratory | | |
| B9 | Not testable on TL1.0 (whole-word verbs, no ending tokens) | | |
| C1 | Exploratory on TL1.0: P77 Spanish therapy +50.3 [35.3, 65.3]; other intervals too wide | | |
| C2 | Exploratory on TL1.0: not supported (P14 EN→es +7.9 [−22.3, 38.0]; P77 EN→es +6.8 [−55.9, 69.5]; P77 ES→en +8.3 [−53.1, 69.7]) | | |
| C3 | Not testable on TL1.0 (no shared vs specific design) | | |
| C4 | Not testable on TL1.0 (no maintenance runs) | | |
| C5 | Exploratory (later) | | |
