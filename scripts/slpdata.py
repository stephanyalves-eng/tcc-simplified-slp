"""Load the tables transcribed from the article (data/*.csv) into plain Python structures.

Every value here is read from the CSV files, which are transcriptions of the published tables.
Nothing is estimated except data/layout_positions.csv, which holds approximate block positions
traced from Figures 24 to 27 for the schematic redraws (not measurements).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# order of the process steps in Tables 2 and 3
STEPS = ["Dim.", "Serra mármore", "Serra de bancada", "Corte detalhado", "Col.", "Ac.", "Pol.", "Arm."]
STEPS_EN = [
    "Sizing",
    "Marble saw",
    "Bench saw",
    "Detailed cutting",
    "Gluing",
    "Finishing",
    "Polishing",
    "Storage",
]


def rows(name: str) -> list[dict[str, str]]:
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(v: str) -> float | None:
    v = v.strip()
    return None if v in ("", "-") else float(v)


@dataclass
class Study:
    activities: list[dict]
    routings: list[dict]
    from_to: list[list[float | None]]  # [from][to], None where the table shows "-"
    rel_prod: list[list[str]]  # Table 3, same layout
    percentiles: dict[float, float]
    chart: dict[tuple[int, int], tuple[str, int | None]]  # Figure 20 pairs
    quadro5: dict[str, int]
    reasons: dict[int, str]
    physical: list[dict]
    evaluation: list[dict]
    rating_values: dict[str, int]
    distances: list[dict]
    facts: dict[str, str]
    positions: dict[str, dict[int, tuple[float, float, float, float]]]

    def name(self, i: int) -> str:
        return next(a["activity_en"] for a in self.activities if int(a["id"]) == i)

    def area(self, i: int) -> float:
        return next(float(a["area_m2"]) for a in self.activities if int(a["id"]) == i)

    def total(self, layout: str) -> int:
        return int(next(r for r in self.evaluation if r["factor_no"] == "total")[f"score_{layout}"])

    def distance(self, layout: str) -> float:
        return float(next(r for r in self.distances if r["leg"] == "total")[f"layout_{layout}_m"])


def load() -> Study:
    ft = [[num(r[k]) for k in list(r)[1:]] for r in rows("from_to_chart.csv")]
    rp = [[r[k] for k in list(r)[1:]] for r in rows("relationship_production.csv")]
    chart = {
        (int(r["activity_a"]), int(r["activity_b"])): (
            r["rating"],
            int(r["reason_code"]) if r["reason_code"] else None,
        )
        for r in rows("relationship_chart.csv")
    }
    pos: dict[str, dict[int, tuple[float, float, float, float]]] = {}
    for r in rows("layout_positions.csv"):
        pos.setdefault(r["layout"], {})[int(r["id"])] = (
            float(r["x"]),
            float(r["y"]),
            float(r["w"]),
            float(r["h"]),
        )
    return Study(
        activities=rows("activities.csv"),
        routings=rows("product_routings.csv"),
        from_to=ft,
        rel_prod=rp,
        percentiles={float(r["k"]): float(r["published_value"]) for r in rows("percentile_thresholds.csv")},
        chart=chart,
        quadro5={
            r["rating"]: int(r["published_count"])
            for r in rows("closeness_classes_quadro5.csv")
            if r["rating"] != "total"
        },
        reasons={int(r["code"]): r["reason_en"] for r in rows("reason_codes.csv")},
        physical=rows("physical_requirements.csv"),
        evaluation=rows("evaluation_factors.csv"),
        rating_values={r["rating"]: int(r["value"]) for r in rows("rating_values.csv")},
        distances=rows("travel_distances.csv"),
        facts={r["fact"]: r["value"] for r in rows("study_facts.csv")},
        positions=pos,
    )
