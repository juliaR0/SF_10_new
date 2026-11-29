# TL2.0e (final TL2.0)

## Stage d's grammar without copulars (J, Nov 28: copulars moved to TL3.0 after the stage-e copular experiment; pre-set rule, D11). Types: INTR, TRANS-ACT, TRANS-PASS, DAT-PD, DAT-SPEC, with plurals and agreement. 64 structure rows, 90 lexicon rows (no adjectives, no copula). Final battery: 1,520 items per language (3,040 total). Built with: tools/build\_tl.py \--stage e \--no-cop Check: 3 seeded healthy twins (seeds 1, 2, 3), mix 0.5, 20 epochs, sizes hidden 80 ± 4 / compress 56 ± 4 (option A, reproducible from the seed).

## Exact match (%, mean over kept twins, last epoch):

| Type | English | Spanish | Learned |
| :---- | :---- | :---- | :---- |
| INTR | 100.0 | 100.0 | yes |
| TRANS-ACT | 100.0 | 100.0 | yes |
| TRANS-PASS | 100.0 | 100.0 | yes |
| DAT-PD | 99.7 | 100.0 | yes |
| DAT-SPEC | 100.0 | 100.0 | yes |

## Twin sizes (hidden, compress, fw): seed 1 (78, 53, 15), seed 2 (76, 53, 15), seed 3 (79, 60, 15). Switches 0%; no twin screened out; copular guard (P14-style mix) passed.

## My notes:

- ## Every type learned by all 3 seeded twins, in both languages.

- ## The English double object (DAT-SPEC), which failed in some twins while copulars were in the language, is learned by every twin without them (consistent with a capacity limit).

- ## Sentence reading: no grammar errors; known meaning oddities kept as limitations (animals as givers, same noun in two roles).

- ## Copular experiment (12 twins): see toylang/TL2.0e\_exp\_\* and analysis/quickcheck\_TL2.0e\_\*.

- ## Status: final, pending the native-Spanish check; then tag toylang-v2.0.

## 