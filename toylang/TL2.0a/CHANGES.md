# TL2.0a

Added in this stage: ending tokens on INTR, TRANS-ACT, DAT-PD, COP; pro-drop; TL1.0 bug fixes.
Built with tools/build_tl.py --stage a --plural yes; 40 structure rows; battery {'es': np.int64(920), 'en': np.int64(920)} per language.
Quick check: 3 healthy twins (seeds [1, 2, 3]), mix 0.5, 20 epochs, hidden 80 / compress 56.
Screened out: none.

Exact match (%, mean over kept twins, last epoch):

lang          en     es  LEARNED
type                            
COP        100.0   90.0  NOT YET
DAT-PD     100.0  100.0      yes
INTR       100.0  100.0      yes
TRANS-ACT  100.0  100.0      yes

My notes (sentence reading, anything odd, decision for the next stage):
-
