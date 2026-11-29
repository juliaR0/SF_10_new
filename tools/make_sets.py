#!/usr/bin/env python3
"""make_sets.py: makes the TL2.0 sentence files with the repo's own generator (SetsGenerator).

Two modes (one line each in a Colab cell, from inside the dual_path folder):

1) Build the fixed battery ONCE per stage (same test for every twin, equal counts per language):
    python tools/make_sets.py --battery-only src toylang/TL2.0a
   writes toylang/TL2.0a/battery.in + battery_key.csv

2) Make one twin's folder (its own training set; the battery is copied in as test.in):
    python tools/make_sets.py src toylang/TL2.0a sets/tl20a_seed1 --seed 1 --mix 0.5
   writes sets/tl20a_seed1/input/... and sets/tl20a_seed1/<seed>/training.in + test.in
   + translation_overlap.csv (which battery items have their translation in this twin's training set)

Reviewed version, Nov 27 2026 (fixes 12-18 and decision 19 = A with labels; see the mission log).
Never uses the repo's --only-generate-test flag (it empties training.in, fact F6).
"""
import argparse
import os
import re
import shutil
import sys
import tempfile
from collections import Counter

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--battery-only", action="store_true", help="build the stage's battery and stop")
ap.add_argument("src", help="the repo's src folder")
ap.add_argument("tldir", help="the stage folder, e.g. toylang/TL2.0a")
ap.add_argument("out", nargs="?", help="the twin's folder (twin mode only)")
ap.add_argument("--seed", type=int, default=None)
ap.add_argument("--mix", type=float, default=None, help="share of English (L2) in training, e.g. 0.5")
ap.add_argument("--ntrain", type=int, default=6400)                 # decision D7
ap.add_argument("--per-row", type=int, default=20)                  # battery items per row, per language
ap.add_argument("--per-row-canon", type=int, default=80)            # fix 15: the 4 canonicity rows
ap.add_argument("--es-overt", type=float, default=0.3)              # fix 12: decision D10 (was 1.0)
ap.add_argument("--battery-seed", type=int, default=2027)
a = ap.parse_args()
sys.path.insert(0, a.src)
from modules.corpus_generator import SetsGenerator  # noqa: E402

KEY_COLS = ["structure_id", "type", "n_args", "canonical", "voice", "tense", "aspect", "subject", "number",
            "shared", "sec_args", "sec_canon", "sec_tense", "sec_agree", "sec_transfer"]
labels = pd.read_csv(f"{a.tldir}/structures.csv")
has_l2 = "message_l2" in labels.columns


def make_gen(input_dir, sim_dir, mix):
    return SetsGenerator(allow_free_structure_production=False, lang=["es", "en"],
                         lexicon_csv=f"{a.tldir}/lexicon.csv", structures_csv=f"{a.tldir}/structures.csv",
                         num_training=a.ntrain, randomize=False, l2_decimal=mix, l2_decimal_dev=0,
                         root_simulations_path=os.path.dirname(sim_dir), generator_timeout=600,
                         input_dir=input_dir, sim_results_dir=sim_dir,
                         l1_overt_pronouns=a.es_overt, l2_overt_pronouns=1.0)


def row_message(r, lang):
    """English uses message_l2 where a row has one (DAT-SPEC, fact F4)."""
    if lang == "en" and has_l2 and isinstance(r["message_l2"], str):
        return r["message_l2"]
    return r["message"]


def write_pairs(path, pairs):
    with open(path, "w", encoding="utf-8") as f:   # the repo's own file format: sentence## message
        for sentence, message in pairs:
            f.write(f"{sentence}## {message}\n")


def read_pairs(path):
    pairs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            sentence, message = line.rstrip("\n").split("## ")
            pairs.append((sentence, message))
    return pairs


def seen(message):
    """The message as the model sees it: the model drops gender tags when it reads a set (formatter.py,
    unless --gender), so duplicates and overlap are judged on this form (fix 25)."""
    return re.sub(",(M|F|M-F);", ";", message.strip())


def meaning(message):
    """A message as the model sees it, without its language tag, roles in a fixed order (translation overlap)."""
    parts = [p for p in seen(message).split(";") if not p.startswith("TARGET-LANG=")]
    return ";".join(sorted(parts))


def lang_of(message):
    return message.split("TARGET-LANG=")[1].split(";")[0]


# ---------------- mode 1: the battery (once per stage) ----------------
if a.battery_only:
    tmp = tempfile.mkdtemp()                       # the generator writes helper files; keep them out of toylang/
    gen = make_gen(f"{tmp}/input", f"{tmp}/1", mix=0.5)
    gen.random.seed(a.battery_seed)
    battery, key = [], []
    for lang in ["es", "en"]:
        for _, r in labels.iterrows():
            n = a.per_row_canon if r["sec_canon"] == 1 else a.per_row
            structs = [[f"{row_message(r, lang)};TARGET-LANG={lang}", r[lang]]] * n
            import numpy as np
            pairs = gen.generate_sentences(np.array(structs, dtype=object), fname="battery",
                                           exclude_test_sentences=battery)
            battery += pairs
            for sent, msg in pairs:
                key.append(dict(target_sentence=sent, message=msg, lang=lang, **{c: r[c] for c in KEY_COLS}))
    key = pd.DataFrame(key)
    key.insert(0, "item_id", [f"{l.upper()}-{i + 1:04d}" for l, i in
                              zip(key["lang"], key.groupby("lang").cumcount())])   # fix 17
    dups = len(battery) - len({seen(m) for _, m in battery})
    if dups:
        sys.exit(f"ERROR: {dups} battery items are identical as the model sees them (gender tags removed)")
    write_pairs(f"{a.tldir}/battery.in", battery)
    key.to_csv(f"{a.tldir}/battery_key.csv", index=False)
    shutil.rmtree(tmp)
    print("BATTERY", a.tldir, "| items per language:", {k: int(v) for k, v in key["lang"].value_counts().items()})
    print(key.pivot_table(index="type", columns="lang", values="item_id", aggfunc="count"))   # fix 18
    print("items per section, per language:")
    print(key.groupby("lang")[["sec_args", "sec_canon", "sec_tense", "sec_agree", "sec_transfer"]].sum())
    sys.exit(0)

# ---------------- mode 2: one twin ----------------
if a.out is None or a.seed is None or a.mix is None:
    sys.exit("ERROR: twin mode needs OUT, --seed and --mix (e.g. sets/tl20a_seed1 --seed 1 --mix 0.5)")
if not os.path.isfile(f"{a.tldir}/battery.in"):
    sys.exit(f"ERROR: no battery in {a.tldir}. Run --battery-only first.")
if os.path.isdir(a.out):                           # fix 14: never reuse an old twin folder
    shutil.rmtree(a.out)
input_dir, sim_dir = f"{a.out}/input", f"{a.out}/{a.seed}"   # fix 13 corrected (fix 26): the model reads
# OUT/<simulation number>/ and seeds the starting weights with that number, so folder = seed (run it with
# --sim-from SEED --sim-to SEED); one twin per OUT folder
os.makedirs(sim_dir)
battery = read_pairs(f"{a.tldir}/battery.in")
gen = make_gen(input_dir, sim_dir, mix=a.mix)

gen.random.seed(a.seed)
structs = gen.generate_sentence_structures(a.ntrain)
train = gen.generate_sentences(structs, fname="training.in", exclude_test_sentences=battery)
train_before_prodrop = list(train)
train = gen.manipulate_pronouns(train)
write_pairs(f"{sim_dir}/training.in", train)
shutil.copy(f"{a.tldir}/battery.in", f"{sim_dir}/test.in")   # the battery is every twin's test.in
gen.save_lexicon_and_structures_to_csv()
open(f"{input_dir}/target_lang.in", "w", encoding="utf-8").write("es\nen")

# ---- checks (fix 18) ----
same_lang_overlap = len({seen(m) for _, m in battery} & {seen(m) for _, m in train_before_prodrop})
train_meanings = {}
for _, m in train_before_prodrop:
    train_meanings.setdefault(meaning(m), set()).add(lang_of(m))
key = pd.read_csv(f"{a.tldir}/battery_key.csv")
other = {"es": "en", "en": "es"}
key["translation_in_training"] = [int(other[l] in train_meanings.get(meaning(m), set()))
                                  for m, l in zip(key["message"], key["lang"])]
key[["item_id", "lang", "type", "translation_in_training"]].to_csv(f"{a.out}/translation_overlap.csv", index=False)

lookup = {}
for _, r in labels.iterrows():
    for lang in ("es", "en"):
        lookup[(row_message(r, lang), r[lang])] = r["type"]
counts = Counter((lookup[(m.split(";TARGET-LANG=")[0], t)], lang_of(m)) for m, t in structs)
pron_es = [m for _, m in train if lang_of(m) == "es" and "=pron" in m]
kept = sum(1 for m in pron_es if "AGENT:0.5" not in m)

print("TWIN", a.out, "| seed", a.seed, "| mix (English share)", a.mix)
print("training", len(train), "| per language:", dict(Counter(lang_of(m) for _, m in train)))
print(pd.Series(counts).unstack().fillna(0).astype(int))
print(f"Spanish pronoun sentences kept overt: {kept} of {len(pron_es)} = {100 * kept / max(len(pron_es), 1):.1f}%")
print("battery (test.in)", len(battery), "| same-language overlap with training (must be 0):", same_lang_overlap)
print("translation overlap (labelled, decision 19 A):",
      {k: float(v) for k, v in key.groupby("lang")["translation_in_training"].mean().round(3).items()})
if same_lang_overlap:
    sys.exit("ERROR: battery items found in training")
