# TL2.0c

Added in this stage: DAT-SPEC (English double object, Spanish clitic doubling).
Built with tools/build_tl.py --stage c --plural yes; 54 structure rows; battery {'es': np.int64(1320), 'en': np.int64(1320)} per language.
Quick check: 3 healthy twins (seeds [1, 2, 3]), mix 0.5, 20 epochs, hidden 80 / compress 56.
Screened out: none.

Exact match (%, mean over kept twins, last epoch):

lang           en     es  LEARNED
type                             
COP           8.3    5.0  NOT YET
DAT-PD      100.0   98.3      yes
DAT-SPEC     99.9  100.0      yes
INTR        100.0  100.0      yes
TRANS-ACT   100.0   97.1      yes
TRANS-PASS  100.0  100.0      yes

My notes:
- Sentence reading: no grammar errors. Clitic doubling and double object read
  correctly (un perro le pasa -pas un vaso a_ el padre; he was show -prg the
  brother the plate). Spanish DAT-PD without "le" (él está presta -ger una carta
  a_ un hombre) is grammatical but less natural; checker may flag (known trade-off).
- DAT-SPEC LEARNED: 99.6-100% exact, both languages, all 3 twins; no mixing with
  DAT-PD (95-100%). Passives still 100%.
- TRANS-ACT Spanish 97.1% (seed 2: object omission with "esconde": el niño esconde .).
- COP NOT LEARNED: 2.5-11% for all twins, both languages, flat at chance
  (1/16 = 6.25%) from epoch 1 to 20; right copula and gender, wrong adjective.
  Messages and adjective frequencies checked: correct and balanced. Cause unknown.
- Decision: copulars set aside; decide at stage e (one fix tried in parallel
  twins, e.g. --gender or a bigger share, or drop per D11). Copula omission is a
  classic agrammatic error, which argues for trying a fix before dropping.
- Copular guard (P14-style mix, 7% English): PASSED (exit 0; 994 Spanish copulars
  generated, no timeout, overlap 0).
