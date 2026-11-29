#!/usr/bin/env python3
"""score.py: quick-check scorer for TL2.0 stages (exact match + pro-drop rule).

Usage (one line in a Colab cell, from inside the dual_path folder):
    python tools/score.py toylang/TL2.0a --runs simulations/tl20a_seed1 simulations/tl20a_seed2 simulations/tl20a_seed3
           --sets sets/tl20a_seed1 sets/tl20a_seed2 sets/tl20a_seed3 --out analysis/quickcheck_TL2.0a.csv

Reads each run's test.csv (the model's output) and the stage's battery_key.csv (the labels).
Writes OUT (final epoch: one row per twin x type x language) and OUT with _curve (exact match by epoch).

Quick-check rule (# RULE, J, Nov 27): a type is LEARNED if the mean exact match over the kept twins is >= 95%
in both languages at the last epoch. A twin whose better language scores < 70% is screened out (noted, not averaged).

Rules used: S1 exact match (tokens and order), S2 a sentence-initial el / ella in Spanish is deleted from both
sentences before comparing (pro-drop is not an error), S4 switch = any token that exists only in the other
language (endings included). Full error categories (S3, S5-S8) come later, before Step 7.
Reviewed version, Nov 27 2026 (fixes 20-24; see the mission log).
"""
import argparse
import glob
import os
import re
import sys

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("tldir", help="stage folder with battery_key.csv and lexicon.csv, e.g. toylang/TL2.0a")
ap.add_argument("--runs", nargs="+", required=True, help="the twins' simulation folders")
ap.add_argument("--sets", nargs="*", default=[], help="the twins' sets folders (for translation_overlap.csv)")
ap.add_argument("--out", required=True, help="e.g. analysis/quickcheck_TL2.0a.csv")
ap.add_argument("--epoch", default="last", help="epoch to report (default: each run's last)")
ap.add_argument("--learned", type=float, default=95.0)
ap.add_argument("--screen", type=float, default=70.0)
a = ap.parse_args()
if a.sets and len(a.sets) != len(a.runs):
    sys.exit("ERROR: give one --sets folder per --runs folder (same order), or none")


def strip_gender(msg):
    """The model removes gender tags when it reads messages (formatter.py, unless --gender): do the same."""
    return re.sub(",(M|F|M-F);", ";", str(msg).strip())


def norm(sentence, lang):
    """S1 + S2: drop the final period, and in Spanish a sentence-initial el / ella."""
    s = str(sentence).strip().rstrip(".").strip()
    return re.sub(r"^(él|ella) ", "", s) if lang == "es" else s


def as_bool(x):
    return str(x).strip().lower() in ("true", "1")


key = pd.read_csv(f"{a.tldir}/battery_key.csv")
key["join_msg"] = key["message"].map(strip_gender)
key["target_sentence"] = key["target_sentence"].str.strip()
lex = pd.read_csv(f"{a.tldir}/lexicon.csv", keep_default_na=False)
words = {l: set(lex[f"morpheme_{l}"]) - {""} for l in ("es", "en")}
only = {"es": words["en"] - words["es"], "en": words["es"] - words["en"]}   # tokens of the OTHER language only

finals, curves = [], []
for i, run in enumerate(a.runs):
    twin = os.path.basename(os.path.normpath(run))
    found = sorted(glob.glob(f"{run}/*/test.csv")) or sorted(glob.glob(f"{run}/test.csv"))
    if len(found) != 1:   # the model writes simulations/<resdir>/<seed>/test.csv
        sys.exit(f"ERROR: expected exactly one test.csv under {run}/<seed>/, found {len(found)}")
    path = found[0]
    df = pd.read_csv(path, on_bad_lines="skip", low_memory=False)
    df = df[pd.to_numeric(df["epoch"], errors="coerce").notna()].copy()   # drop repeated header lines
    df["epoch"] = df["epoch"].astype(int)
    df["target_sentence"] = df["target_sentence"].astype(str).str.strip()
    df["join_msg"] = df["message"].map(strip_gender)
    m = df.merge(key, on=["target_sentence", "join_msg"], how="left", validate="many_to_one")
    unmatched = m["item_id"].isna().sum()
    if unmatched:   # fix 22: never score rows we could not label
        sys.exit(f"ERROR: {twin}: {unmatched} test rows did not match the battery key "
                 f"(example: {m.loc[m.item_id.isna(), 'target_sentence'].iloc[0]})")
    m["exact"] = [norm(p, l) == norm(t, l) for p, t, l in zip(m.produced_sentence, m.target_sentence, m.lang)]
    m["switch"] = [any(w in only[l] for w in str(p).split()) for p, l in zip(m.produced_sentence, m.lang)]
    m["old_strict"] = [as_bool(x) and not as_bool(y) for x, y in zip(m["meaning"], m["is_code_switched"])]
    if a.sets:
        ov = pd.read_csv(f"{a.sets[i]}/translation_overlap.csv")[["item_id", "translation_in_training"]]
        m = m.merge(ov, on="item_id", how="left")

    # learning curve: exact match by epoch and language (mean over structure rows)
    c = m.groupby(["epoch", "lang", "structure_id"]).exact.mean().groupby(["epoch", "lang"]).mean() * 100
    curves.append(c.round(1).rename("exact_pct").reset_index().assign(twin=twin))

    ep = m.epoch.max() if a.epoch == "last" else int(a.epoch)
    f = m[m.epoch == ep]
    by_row = f.groupby(["type", "lang", "structure_id"]).agg(
        exact=("exact", "mean"), old_strict=("old_strict", "mean"), switch=("switch", "mean"), n=("exact", "size"))
    t = by_row.groupby(["type", "lang"]).agg(exact=("exact", "mean"), old_strict=("old_strict", "mean"),
                                             switch=("switch", "mean"), n=("n", "sum")).reset_index()
    for col in ("exact", "old_strict", "switch"):
        t[col] = (t[col] * 100).round(1)
    if a.sets:
        g = f.groupby(["type", "lang", "translation_in_training"]).exact.mean().unstack() * 100
        t = t.merge(g.rename(columns={0: "exact_no_overlap", 1: "exact_overlap"}).round(1).reset_index(),
                    on=["type", "lang"], how="left")
    t.insert(0, "epoch", ep)
    t.insert(0, "twin", twin)
    t.insert(0, "stage", os.path.basename(os.path.normpath(a.tldir)))
    finals.append(t)

    print(f"\n=== {twin} (epoch {ep}) ===")
    print(t.drop(columns=["stage", "twin", "epoch"]).to_string(index=False))
    bad = f[~f.exact]
    for (ty, lg), gg in bad.groupby(["type", "lang"]):
        if len(gg) / max(len(f[(f.type == ty) & (f.lang == lg)]), 1) > 0.05:   # show examples for failing cells
            print(f"  examples, {ty} {lg}:")
            for _, r in gg.head(3).iterrows():
                print(f"    T: {r.target_sentence}\n    P: {r.produced_sentence}")

final = pd.concat(finals, ignore_index=True)
curve = pd.concat(curves, ignore_index=True)

# screening: a twin's better language (mean over its types) must reach the screen threshold
best = final.groupby(["twin", "lang"]).exact.mean().groupby("twin").max()
final["screened_out"] = final["twin"].map(lambda tw: int(best[tw] < a.screen))
kept = final[final.screened_out == 0]
summary = kept.groupby(["type", "lang"]).exact.agg(["mean", "min", "max", "count"]).round(1).unstack("lang")
learned = kept.groupby(["type", "lang"]).exact.mean().unstack("lang")
learned["LEARNED"] = (learned.min(axis=1) >= a.learned).map({True: "yes", False: "NOT YET"})

os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
final.to_csv(a.out, index=False)
curve.to_csv(a.out.replace(".csv", "_curve.csv"), index=False)

print("\n=== SUMMARY over kept twins (exact match %, mean / min / max / twins) ===")
print(summary.to_string())
print(f"\nscreened out (better language < {a.screen}%):", list(best[best < a.screen].index) or "none")
print(f"\nLEARNED = mean exact >= {a.learned}% in BOTH languages:")
print(learned.round(1).to_string())
print("\nwrote", a.out, "and", a.out.replace(".csv", "_curve.csv"))
