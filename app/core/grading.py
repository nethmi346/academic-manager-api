from __future__ import annotations

from decimal import Decimal
from typing import Iterable


GRADE_THRESHOLDS: list[tuple[str, float, float]] = [
    ("A", 85.0, 4.0),
    ("A-", 80.0, 3.7),
    ("B+", 75.0, 3.3),
    ("B", 70.0, 3.0),
    ("B-", 65.0, 2.7),
    ("C+", 60.0, 2.3),
    ("C", 55.0, 2.0),
    ("D", 50.0, 1.0),
    ("F", 0.0, 0.0),
]


def calculate_final_mark(mark_items: Iterable[object]) -> float:
    weighted_sum = Decimal("0")
    for mark in mark_items:
        score = Decimal(str(getattr(mark, "score", 0)))
        weight = Decimal(str(getattr(mark, "weight", 0)))
        weighted_sum += score * weight
    return round(float(weighted_sum / Decimal("100")), 2)


def grade_and_point(final_mark: float) -> tuple[str, float]:
    for grade, threshold, point in GRADE_THRESHOLDS:
        if final_mark >= threshold:
            return grade, point
    return "F", 0.0
