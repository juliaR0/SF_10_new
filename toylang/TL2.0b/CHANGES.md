# TL2.0b

Added in this stage: passive (TRANS-PASS).
Built with tools/build_tl.py --stage b --plural yes; 42 structure rows; battery {'es': np.int64(1080), 'en': np.int64(1080)} per language.
Quick check: 3 healthy twins (seeds [1, 2, 3]), mix 0.5, 20 epochs, hidden 80 / compress 56.
Screened out: none.

Exact match (%, mean over kept twins, last epoch):

lang           en     es  LEARNED
type                             
COP         100.0   92.1  NOT YET
DAT-PD      100.0  100.0      yes
INTR        100.0  100.0      yes
TRANS-ACT   100.0  100.0      yes
TRANS-PASS  100.0  100.0      yes

My notes:
- Sentence reading: no grammar errors. Passives read correctly in both languages
  (la botella fue lleva -prf por un niño; the glass is move -par by a gentleman).
  Pronoun copular gender correct in all 10 shown.
- Meaning oddities (for stage e, not grammar): same noun in two roles
  ("a sister had sell -par a letter to the sister"); animals as givers
  ("the dog is lend -prg a key"); odd verb + object pairs ("kick a key").
- PASSIVES LEARNED: TRANS-PASS 100% exact match, both languages, all 3 twins
  (type-balanced, D6; the smoke test had 0-40% at 4-6% of input).
- COP NOT YET: seed 3 Spanish 76.2% (mean 92.1%), adjective gender after ella,
  the same seed and error as at stage a -> likely a seed effect.
- Decision: go on to stage c; decide COP at stage e (accept + document,
  --gender, more adjectives/epochs, or drop per D11).
