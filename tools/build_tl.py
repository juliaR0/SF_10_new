#!/usr/bin/env python3
"""build_tl.py: writes the two TL2.0 files (lexicon.csv + structures.csv) for one stage.

Usage (one line in a Colab cell, from inside the dual_path folder):
    python tools/build_tl.py OUTDIR --stage a|b|c|d|e [--plural no] [--balance type|row]
                             [--cop-share X] [--no-cop] [--no-datspec]

Stages: a = endings on INTR, TRANS-ACT, DAT-PD, COP (+ pro-drop at generation)
        b = a + passive
        c = b + DAT-SPEC (English double object / Spanish clitic doubling)
        d = c + plurals and agreement
        e = final version (same grammar as d; use --plural no if plurals were dropped at d)
--balance type (default, decision D6) or row (only for comparison).
Stage-e copular experiment options (Nov 27): --cop-share X gives COP X times the share of each other type;
--no-cop leaves copulars out (D11); --no-datspec leaves DAT-SPEC out (diagnostic only, never the real TL2.0).
Reviewed version, Nov 27 2026 (fixes 1, 2, 3, 7, 8 from the review; see the mission log).
"""
import csv
import os
import sys
from collections import Counter

# ---------------- part 1: settings and stage switches ----------------
if len(sys.argv) < 2 or sys.argv[1].startswith("--"):
    sys.exit("ERROR: give the output folder first, e.g. python tools/build_tl.py toylang/TL2.0a --stage a")
out = sys.argv[1]


def flag(name, default=None):
    """Return the word after --name on the command line (or the default)."""
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


stage = flag("--stage")
if stage not in ("a", "b", "c", "d", "e"):  # fix 1: never guess the stage
    sys.exit("ERROR: --stage must be one of a, b, c, d, e (it was missing or misspelled)")
PASSIVE = stage >= "b"
DATIVES = stage >= "c"   # adds DAT-SPEC and the Spanish clitic le
PLURAL = stage >= "d" and flag("--plural", "yes") != "no"   # fix 2: stage e can drop plurals
BALANCE = flag("--balance", "type")
COP_SHARE = float(flag("--cop-share", "1"))
NO_COP = "--no-cop" in sys.argv
if "--no-datspec" in sys.argv:
    DATIVES = False   # also removes the clitic le, which only DAT-SPEC uses
if BALANCE not in ("type", "row"):
    sys.exit("ERROR: --balance must be type or row")
os.makedirs(out, exist_ok=True)

# ---------------- part 2: lexicon ----------------
LEX_COLS = ["morpheme_es", "morpheme_en", "concept", "compositional_concept", "pos", "semantic_gender",
            "syntactic_gender_es", "type", "tense", "aspect", "number", "inactive", "is_cognate", "is_false_friend"]
lex = []


def row(es, en, concept="", pos="", sem="", syn="", typ="", tense="", aspect="", number=""):
    lex.append(dict(morpheme_es=es, morpheme_en=en, concept=concept, compositional_concept=concept, pos=pos,
                    semantic_gender=sem, syntactic_gender_es=syn, type=typ, tense=tense, aspect=aspect,
                    number=number))


row(".", ".", pos=".")
# determiners (number lives in the tense column: the generator ignores the number column, fact F1)
row("la", "the", pos="det", syn="F", typ="def", tense="sg")
row("el", "the", pos="det", syn="M", typ="def", tense="sg")
row("una", "a", pos="det", syn="F", typ="indef", tense="sg")
row("un", "a", pos="det", syn="M", typ="indef", tense="sg")
if PLURAL:
    row("las", "the", pos="det", syn="F", typ="def", tense="pl")
    row("los", "the", pos="det", syn="M", typ="def", tense="pl")
row("él", "he", pos="pron", syn="M", typ="subject")
row("ella", "she", pos="pron", syn="F", typ="subject")

ANIM_M = [("hombre", "man"), ("niño", "boy"), ("padre", "father"), ("hermano", "brother"),
          ("abuelo", "grandfather"), ("sobrino", "nephew"), ("camarero", "waiter"), ("señor", "gentleman"),
          ("perro", "dog"), ("rey", "king")]
ANIM_F = [("mujer", "woman"), ("niña", "girl"), ("madre", "mother"), ("hermana", "sister"),
          ("abuela", "grandmother"), ("sobrina", "niece"), ("camarera", "waitress"), ("señora", "lady"),
          ("gata", "cat"), ("reina", "queen")]
INAN = [("bolígrafo", "pen", "M"), ("libro", "book", "M"), ("juguete", "toy", "M"), ("sombrero", "hat", "M"),
        ("plato", "plate", "M"), ("vaso", "glass", "M"), ("pelota", "ball", "F"), ("llave", "key", "F"),
        ("silla", "chair", "F"), ("caja", "box", "F"), ("carta", "letter", "F"), ("botella", "bottle", "F")]
for es, en in ANIM_M:
    row(es, en, en.upper(), "noun", "M", "M")
for es, en in ANIM_F:
    row(es, en, en.upper(), "noun", "F", "F")
for es, en, g in INAN:
    row(es, en, en.upper(), "noun", "", g)   # no semantic gender = inanimate

ADJ = [("cansado", "cansada", "tired"), ("ocupado", "ocupada", "busy"), ("tranquilo", "tranquila", "calm"),
       ("atento", "atenta", "focused"), ("contento", "contenta", "glad"), ("enfermo", "enferma", "sick"),
       ("listo", "lista", "ready"), ("nervioso", "nerviosa", "nervous"), ("preocupado", "preocupada", "worried"),
       ("callado", "callada", "quiet"), ("enojado", "enojada", "angry"), ("aburrido", "aburrida", "bored"),
       ("asustado", "asustada", "scared"), ("sorprendido", "sorprendida", "surprised"),
       ("despierto", "despierta", "awake"), ("perdido", "perdida", "lost")]
for m, f, en in ([] if NO_COP else ADJ):   # gender as whole words (decision D4); none if COP is dropped
    row(m, en, en.upper(), "adj", "M", "M")
    row(f, "", en.upper(), "adj", "F", "F")   # fix 25: English form on one row only (English has no adjective
    # gender, so with two English rows the generator picked M or F at random and made messages that differ only
    # in a gender tag the model never sees -> hidden duplicates)

NUMS = ["sg", "pl"] if PLURAL else ["sg"]
COP = {("present", "sg"): ("está", "is"), ("past", "sg"): ("estaba", "was"),
       ("present", "pl"): ("están", "are"), ("past", "pl"): ("estaban", "were")}
for (tense, num), (es, en) in COP.items():
    if num in NUMS and not NO_COP:
        row(es, en, "BE", "verb", typ=f"copular_{num}", tense=tense)
AUX = {("present", "progressive", "sg"): ("está", "is"), ("past", "progressive", "sg"): ("estaba", "was"),
       ("present", "perfect", "sg"): ("ha", "has"), ("past", "perfect", "sg"): ("había", "had"),
       ("present", "passive", "sg"): ("es", "is"), ("past", "passive", "sg"): ("fue", "was"),
       ("present", "progressive", "pl"): ("están", "are"), ("past", "progressive", "pl"): ("estaban", "were"),
       ("present", "perfect", "pl"): ("han", "have"), ("past", "perfect", "pl"): ("habían", "had"),
       ("present", "passive", "pl"): ("son", "are"), ("past", "passive", "pl"): ("fueron", "were")}
for (tense, aspect, num), (es, en) in AUX.items():
    if num in NUMS and (PASSIVE or aspect != "passive"):
        row(es, en, pos="aux", typ=num, tense=tense, aspect=aspect)

# ending tokens: no concept, different strings per language (fact F9)
row("-pas", "-pst", pos="past")
row("-ger", "-prg", pos="prg")
row("-prf", "-par", pos="prf")
row("", "-3sg", pos="agr3sg")
if PLURAL:
    row("-3pl", "", pos="agr3pl")
    row("-plu", "-pl", pos="plu")

VERBS = {
    "intrans": [("nada", "swim"), ("salta", "jump"), ("camina", "walk"), ("corre", "run"), ("estornuda", "sneeze"),
                ("baila", "dance"), ("duerme", "sleep"), ("ríe", "laugh"), ("llora", "cry"), ("tose", "cough")],
    "trans": [("empuja", "push"), ("patea", "kick"), ("lleva", "carry"), ("levanta", "lift"), ("toca", "touch"),
              ("mueve", "move"), ("encuentra", "find"), ("esconde", "hide"), ("sostiene", "hold"), ("toma", "take")],
    "double": [("da", "give"), ("tira", "throw"), ("muestra", "show"), ("manda", "send"), ("trae", "bring"),
               ("presta", "lend"), ("vende", "sell"), ("pasa", "pass")],
}
for typ, vs in VERBS.items():
    for es, en in vs:
        row(es, en, en.upper(), "verb", typ=typ)
row("a_", "to", pos="prep", typ="to")
if PASSIVE:
    row("por", "by", pos="by")
if DATIVES:
    row("le", "", pos="clitic")

with open(f"{out}/lexicon.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=LEX_COLS)
    w.writeheader()
    w.writerows(lex)

# ---------------- part 3: structures ----------------
TA = {  # tense-aspect id: (event-sem labels, tense, aspect)
    "PRES": ("SIMPLE,PRESENT", "present", "simple"), "PAST": ("SIMPLE,PAST", "past", "simple"),
    "PRESPROG": ("PRESENT,PROGRESSIVE", "present", "progressive"),
    "PASTPROG": ("PAST,PROGRESSIVE", "past", "progressive"),
    "PRESPERF": ("PRESENT,PERFECT", "present", "perfect"), "PASTPERF": ("PAST,PERFECT", "past", "perfect"),
}


def vgroup(lang, vtype, tense, aspect, num):
    """Verb group template for one language, tense, aspect and number."""
    v = f"verb:{vtype}"
    if aspect == "simple":
        g = v
        if tense == "past":
            g += " past"
        if lang == "en" and tense == "present" and num == "sg":
            g += " agr3sg"
        if lang == "es" and num == "pl":
            g += " agr3pl"
        return g
    suffix = "prg" if aspect == "progressive" else "prf"
    return f"aux:{num}:{tense}:{aspect} {v} {suffix}"


def subj(kind, num):
    if kind == "PRON":
        return "pron"
    if num == "pl":
        return "det:def:pl noun:animate plu"
    return "det::sg noun:animate"


OBJ = "det::sg noun:inanimate"
REC = "prep:to det::sg noun:animate"
rows = []


def sections(type_id, ta, kind, num):
    """Fix 8: which battery sections a row counts in (1 = yes), as in spec section 8."""
    simple_pres_past = ta in ("PRES", "PAST")
    return dict(
        sec_args=int(type_id in ("INTR", "TRANS-ACT", "DAT-PD") and num == "sg"),
        sec_canon=int(type_id in ("TRANS-ACT", "TRANS-PASS") and kind == "NP" and num == "sg" and simple_pres_past),
        sec_tense=int(type_id in ("INTR", "TRANS-ACT") and num == "sg"),
        sec_agree=int(PLURAL and type_id in ("INTR", "TRANS-ACT", "COP", "TRANS-PASS") and kind == "NP"),
        sec_transfer=int(DATIVES and type_id in ("DAT-PD", "DAT-SPEC")),
    )


def add(type_id, ta, kind, num, message, es, en, n_args, canonical, shared, message_l2=""):
    _, tense, aspect = TA[ta]
    r = dict(message=message, es=es, percentage_es=0, en=en, percentage_en=0, message_l2=message_l2,
             structure_id=f"{type_id}_{ta}_{kind}_{num.upper()}", type=type_id, n_args=n_args,
             canonical=canonical, voice="passive" if "PASS" in type_id else "active", tense=tense,
             aspect=aspect, subject=kind, number=num, shared=shared)
    r.update(sections(type_id, ta, kind, num))
    rows.append(r)


for num in NUMS:
    for kind in (["NP", "PRON"] if num == "sg" else ["NP"]):
        ag = "AGENT=pron" if kind == "PRON" else "AGENT="
        pl = ",AGENT-PL" if num == "pl" else ""
        for ta, (sem, tense, aspect) in TA.items():
            S = subj(kind, num)
            V = lambda l, t: vgroup(l, t, tense, aspect, num)
            add("INTR", ta, kind, num, f"{ag};ACTION-LINKING=;EVENT-SEM={sem},AGENT,ACTION-LINKING{pl}",
                f"{S} {V('es', 'intrans')}", f"{S} {V('en', 'intrans')}", 1, 1, "shared")
            add("TRANS-ACT", ta, kind, num,
                f"{ag};ACTION-LINKING=;PATIENT=;EVENT-SEM={sem},AGENT,ACTION-LINKING,PATIENT:0.5{pl}",
                f"{S} {V('es', 'trans')} {OBJ}", f"{S} {V('en', 'trans')} {OBJ}", 2, 1, "shared")
            if num == "sg":   # no plural datives (decision D12 / spec section 3)
                msg = f"{ag};ACTION-LINKING=;PATIENT=;RECIPIENT=;EVENT-SEM={sem},AGENT,ACTION-LINKING,"
                add("DAT-PD", ta, kind, num, msg + "PATIENT,RECIPIENT:0.5",
                    f"{S} {V('es', 'double')} {OBJ} {REC}", f"{S} {V('en', 'double')} {OBJ} {REC}",
                    3, 1, "shared")
                if DATIVES:
                    # recipient in focus: Spanish clitic doubling (theme first), English double object
                    # (recipient first, so English gets its own role order in message_l2, fact F4)
                    msg2 = f"{ag};ACTION-LINKING=;RECIPIENT=;PATIENT=;EVENT-SEM={sem},AGENT,ACTION-LINKING,"
                    add("DAT-SPEC", ta, kind, num, msg + "PATIENT:0.5,RECIPIENT",
                        f"{S} clitic {V('es', 'double')} {OBJ} {REC}",
                        f"{S} {V('en', 'double')} det::sg noun:animate {OBJ}", 3, 1, "specific",
                        message_l2=msg2 + "PATIENT:0.5,RECIPIENT")
            if aspect == "simple" and not NO_COP:   # copular: simple present + past only (decision D3)
                add("COP", ta, kind, num, f"{ag};ACTION-LINKING=;ATTR=;EVENT-SEM={sem},AGENT,ACTION-LINKING,ATTR{pl}",
                    f"{S} verb:copular_{num}:{tense} adj:animate" + (" plu" if num == "pl" else ""),
                    f"{S} verb:copular_{num}:{tense} adj:animate", 1, 1, "shared")
            if aspect == "simple" and PASSIVE and kind == "NP":   # fix 7: noun-subject passives only
                psub = "det::sg noun:inanimate" if num == "sg" else "det:def:pl noun:inanimate plu"
                ppl = ",PATIENT-PL" if num == "pl" else ""
                pv = f"aux:{num}:{tense}:passive verb:trans prf by det::sg noun:animate"
                add("TRANS-PASS", ta, kind, num,
                    f"PATIENT=;ACTION-LINKING=;AGENT=;EVENT-SEM={sem},AGENT:0.5,ACTION-LINKING,PATIENT{ppl}",
                    f"{psub} {pv}", f"{psub} {pv}", 2, 0, "shared")

# ---------------- part 4: frequencies and saving ----------------
n_per_type = Counter(r["type"] for r in rows)
for r in rows:  # percentages sum to 100 per language
    if BALANCE == "row":
        r["percentage_es"] = r["percentage_en"] = round(100 / len(rows), 6)
    else:  # decision D6: every TYPE gets the same share (COP x COP_SHARE), split evenly over its rows
        weight = {t: (COP_SHARE if t == "COP" else 1.0) for t in n_per_type}
        r["percentage_es"] = r["percentage_en"] = round(
            100 * weight[r["type"]] / sum(weight.values()) / n_per_type[r["type"]], 6)
if not any(r["message_l2"] for r in rows):
    for r in rows:
        del r["message_l2"]
with open(f"{out}/structures.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(f"stage {stage} | plural {PLURAL} | DAT-SPEC {DATIVES} | COP {'no' if NO_COP else COP_SHARE} | balance {BALANCE} | lexicon rows {len(lex)} | structure rows {len(rows)}")
print("rows per type:", dict(n_per_type))
print("share per type (%):", {t: round(sum(float(r["percentage_es"]) for r in rows if r["type"] == t), 1)
                              for t in n_per_type})
print("rows in each section:", {s: sum(r[s] for r in rows) for s in
                                ("sec_args", "sec_canon", "sec_tense", "sec_agree", "sec_transfer")})
print("wrote", f"{out}/lexicon.csv", "and", f"{out}/structures.csv")
