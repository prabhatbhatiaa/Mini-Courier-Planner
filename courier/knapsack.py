import csv
from pathlib import Path
from typing import List, Tuple

from .models import Parcel


def compute_parcel_value(parcel: Parcel) -> float:
    # Combine priority with a small bonus for tighter deadlines
    urgency_bonus = max(0.0, 120.0 - parcel.deadline_min) / 30.0
    return round(parcel.priority * 10.0 + urgency_bonus, 2)


def solve_knapsack(
    parcels: List[Parcel], capacity_kg: float
) -> Tuple[List[Parcel], List[Parcel], List[List[float]]]:
    # Bottom-up 0/1 Knapsack using 0.5 kg steps so fractional weights index cleanly
    n = len(parcels)
    cap_units = max(0, int(round(capacity_kg * 2)))

    dp: List[List[float]] = [[0.0] * (cap_units + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        p = parcels[i - 1]
        w = p.weight_units
        v = p.value if p.value > 0 else compute_parcel_value(p)
        for cap in range(cap_units + 1):
            if w <= cap:
                dp[i][cap] = max(dp[i - 1][cap], dp[i - 1][cap - w] + v)
            else:
                dp[i][cap] = dp[i - 1][cap]

    # Backtrack to recover selected parcels
    selected: List[Parcel] = []
    deferred: List[Parcel] = []
    rem = cap_units

    for i in range(n, 0, -1):
        p = parcels[i - 1]
        if dp[i][rem] != dp[i - 1][rem]:
            selected.append(p)
            rem -= p.weight_units
        else:
            deferred.append(p)

    selected.reverse()
    deferred.reverse()
    return selected, deferred, dp


def export_dp_table(dp: List[List[float]], parcels: List[Parcel], out_path: Path) -> None:
    """Save the DP table to CSV as evidence of Phase 2 execution."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cap_units = len(dp[0]) - 1 if dp else 0
    headers = ["parcel_id"] + [f"{u * 0.5:.1f}kg" for u in range(cap_units + 1)]

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for i, row in enumerate(dp):
            label = "0_empty" if i == 0 else parcels[i - 1].parcel_id
            writer.writerow([label] + [f"{val:.1f}" for val in row])
