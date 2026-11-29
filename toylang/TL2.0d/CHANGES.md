# TL2.0d

Added in this stage: plurals and agreement.
Built with tools/build_tl.py --stage d --plural yes; 70 structure rows; battery {'es': np.int64(1640), 'en': np.int64(1640)} per language.
Quick check: 3 healthy twins (seeds [1, 2, 3]), mix 0.5, 20 epochs, hidden 80 / compress 56.
Screened out: none.

Exact match (%, mean over kept twins, last epoch):

lang           en     es  LEARNED
type                             
COP           7.5    4.4  NOT YET
DAT-PD      100.0   99.9      yes
DAT-SPEC    100.0  100.0      yes
INTR        100.0  100.0      yes
TRANS-ACT   100.0  100.0      yes
TRANS-PASS  100.0  100.0      yes

My notes:
- PLURALS + AGREEMENT LEARNED: INTR (360 items incl. plural rows), TRANS-ACT (480),
  TRANS-PASS (200) = 100% exact match, both languages, all 3 twins. Adding plurals
  did not hurt any earlier type (DAT-PD 99.6-100%, DAT-SPEC 100%, switches 0%).
- COP still at chance (3.3-11.7%): right copula and gender, wrong adjective.
- Lead: COP learned at a and b, fails exactly when DAT-SPEC is in the language
  (stages c, d). Test at stage e with parallel twins (without DAT-SPEC / --gender /
  bigger COP share / more epochs) before deciding to keep or drop COP (D11).
- Decision: plurals stay in TL2.0 (stage d is not dropped).
