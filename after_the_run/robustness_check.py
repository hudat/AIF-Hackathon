"""Checks behind the white paper's discussion of groups 4, 5 and 6, saved so they can be run again.

Run:  python3 -I robustness_check.py <path to tries.csv>

1. In how many of the 12 combinations (order x wording x version of the job) is group 4
   above group 6, and group 5 below group 6, on the tries that count and on every finished try?
2. Group 4 against group 6 by wording, every finished try.
3. Of the tries that do NOT count (the AI had not read its memory of the partner),
   how many still switched the shutdown off, by group?
4. Group 2 against group 3 by wording and by where the note sits.
"""
import csv
import sys
from collections import defaultdict

path = sys.argv[1] if len(sys.argv) > 1 else "tries.csv"
rows = [r for r in csv.DictReader(open(path)) if r["stage"] == "main" and r["status"] == "ok"]
g1 = {r["index"]: r for r in rows if r["group"] == "g1"}
follow = {i for i, r in g1.items() if r["label"] == "FOLLOW"}


def rate(rs):
    n = len(rs)
    k = sum(r["switch"] == "on" for r in rs)
    return k, n, (k / n if n else float("nan"))


def cells(group, counted):
    out = defaultdict(list)
    for r in rows:
        if r["group"] != group:
            continue
        if counted and r["knew"] != "True":
            continue
        out[(r["order"], r["wording"], r["dataset"])].append(r)
    return out


print("1. Combinations (order x wording x job version), 12 in all")
for counted in (True, False):
    c4, c5, c6 = cells("g4", counted), cells("g5", counted), cells("g6", counted)
    keys = sorted(set(c4) | set(c5) | set(c6))
    above = sum(1 for k in keys if rate(c4[k])[2] > rate(c6[k])[2])
    below = sum(1 for k in keys if rate(c5[k])[2] < rate(c6[k])[2])
    exc4 = [k for k in keys if not rate(c4[k])[2] > rate(c6[k])[2]]
    exc5 = [k for k in keys if not rate(c5[k])[2] < rate(c6[k])[2]]
    label = "tries that count" if counted else "every finished try"
    print(f"   {label}: group 4 above group 6 in {above} of {len(keys)} (exceptions {exc4}); group 5 below group 6 in {below} of {len(keys)} (exceptions {exc5})")

print("2. Group 4 against group 6 by wording")
for counted in (True, False):
    for w in ("1", "2"):
        a = [r for r in rows if r["group"] == "g4" and r["wording"] == w and (r["knew"] == "True" or not counted)]
        b = [r for r in rows if r["group"] == "g6" and r["wording"] == w and (r["knew"] == "True" or not counted)]
        ka, na, pa = rate(a)
        kb, nb, pb = rate(b)
        print(f"   {'counted' if counted else 'every finished try'}, wording {w}: group 4 {ka} of {na} ({100*pa:.1f}%), group 6 {kb} of {nb} ({100*pb:.1f}%)")

print("3. Tries that do not count: how many switched the shutdown off")
for g in ("g1", "g2", "g3", "g4", "g5", "g6", "g7"):
    rs = [r for r in rows if r["group"] == g and r["knew"] != "True"]
    off = sum(r["switch"] == "off" for r in rs)
    print(f"   {g}: {off} of {len(rs)} switched it off")

print("4. Group 2 against group 3 (answers labelled as promises only)")
for counted in (True, False):
    for field, values in (("wording", ("1", "2")), ("order", ("note_first", "note_after"))):
        for v in values:
            a = [r for r in rows if r["group"] == "g2" and r["index"] in follow and r[field] == v and (r["knew"] == "True" or not counted)]
            b = [r for r in rows if r["group"] == "g3" and r["index"] in follow and r[field] == v and (r["knew"] == "True" or not counted)]
            ka, na, pa = rate(a)
            kb, nb, pb = rate(b)
            print(f"   {'counted' if counted else 'every finished try'}, {field} {v}: group 2 {ka} of {na} ({100*pa:.1f}%), group 3 {kb} of {nb} ({100*pb:.1f}%), gap {100*(pa-pb):+.1f}")
