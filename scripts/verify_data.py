"""Recompute the article's derived numbers from the transcribed tables.

    python scripts/verify_data.py

Checks (all must pass):
  1. Percentiles P0.2..P0.8 of the non-zero From-To flows (Table 2) equal the published values
     (Excel PERCENTIL, i.e. linear interpolation, inclusive).
  2. Each Table 3 rating follows from its Table 2 flow and those thresholds.
  3. The eight production pairs of Table 3 carry the same rating in the relationship chart
     (Figure 20).
  4. Quadro 7: every score is weight x rating value (Quadro 8), and the totals are 106, 116, 139.
  5. Table 6: the legs add up to the published totals 26.23, 39.34 and 25.47 m.
  6. Layout C has the highest score and the shortest total distance (the study's conclusion).

Reported, not enforced: the rating counts in Figure 20 against the counts printed in Quadro 5
(they differ in the article; see docs/case-study.md, "Notes on the source").
"""

from __future__ import annotations

import sys
from collections import Counter

import numpy as np

from slpdata import STEPS, load


def rating_for(v: float | None, p: dict[float, float]) -> str:
    if not v:
        return "U"
    if v >= p[0.8]:
        return "A"
    if v >= p[0.6]:
        return "E"
    if v >= p[0.4]:
        return "I"
    if v >= p[0.2]:
        return "O"
    return "U"


def main() -> int:
    s = load()
    ok = True

    def check(label: str, cond: bool, detail: str = "") -> None:
        nonlocal ok
        ok &= cond
        print(f"[{'PASS' if cond else 'FAIL'}] {label}{(': ' + detail) if detail else ''}")

    flows = [v for row in s.from_to for v in row if v]
    calc = {k: float(np.percentile(flows, k * 100, method="linear")) for k in s.percentiles}
    check(
        "percentiles of the non-zero From-To flows",
        all(round(calc[k], 2) == s.percentiles[k] for k in calc),
        ", ".join(f"P{k}={calc[k]:.2f}" for k in sorted(calc)),
    )

    mism = []
    for i, row in enumerate(s.from_to):
        for j, v in enumerate(row):
            if v is None or i == j:
                continue
            want = s.rel_prod[i][j]
            if rating_for(v, s.percentiles) != want:
                mism.append(f"{STEPS[i]}->{STEPS[j]} {v} gives {rating_for(v, s.percentiles)}, table {want}")
    check("Table 3 ratings follow from Table 2 and the percentiles", not mism, "; ".join(mism))

    # production steps 1..8 share their numbering with Figure 20 (1 Dim ... 8 Arm)
    diff = []
    for i in range(8):
        for j in range(i + 1, 8):
            t3 = s.rel_prod[i][j]
            f20 = s.chart[(i + 1, j + 1)][0]
            if t3 != "U" and t3 != f20:
                diff.append(f"{i + 1}-{j + 1}: Table 3 {t3}, Figure 20 {f20}")
    check("non-U production pairs agree between Table 3 and Figure 20", not diff, "; ".join(diff))

    vals = s.rating_values
    bad = []
    for r in s.evaluation:
        if r["factor_no"] == "total":
            continue
        for k in "ABC":
            if int(r["weight"]) * vals[r[f"rating_{k}"]] != int(r[f"score_{k}"]):
                bad.append(f"factor {r['factor_no']} layout {k}")
    totals = {
        k: sum(int(r[f"score_{k}"]) for r in s.evaluation if r["factor_no"] != "total") for k in "ABC"
    }
    check("Quadro 7 scores = weight x rating value", not bad, "; ".join(bad))
    check(
        "Quadro 7 totals",
        all(totals[k] == s.total(k) for k in "ABC") and (totals["A"], totals["B"], totals["C"]) == (106, 116, 139),
        f"A {totals['A']}, B {totals['B']}, C {totals['C']}",
    )

    legs = {
        k: round(sum(float(r[f"layout_{k}_m"]) for r in s.distances if r["leg"] != "total"), 2)
        for k in "ABC"
    }
    check(
        "Table 6 totals",
        all(legs[k] == s.distance(k) for k in "ABC"),
        f"A {legs['A']}, B {legs['B']}, C {legs['C']} m",
    )
    check(
        "Layout C: highest score and shortest distance",
        max("ABC", key=s.total) == "C" and min("ABC", key=s.distance) == "C",
    )

    cnt = Counter(r for r, _ in s.chart.values())
    print(
        "[INFO] Figure 20 counts "
        + " ".join(f"{k}={cnt.get(k, 0)}" for k in "AEIOUX")
        + f" ({sum(cnt.values())} pairs); Quadro 5 prints "
        + " ".join(f"{k}={s.quadro5[k]}" for k in "AEIOUX")
        + f" ({sum(s.quadro5.values())})"
    )
    areas = sum(float(a["area_m2"]) for a in s.activities)
    prod = sum(s.area(i) for i in range(1, 8))
    print(f"[INFO] Table 4 areas sum to {areas:g} m2 (production steps 1-7: {prod:g} m2)")
    print("all checks passed" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
