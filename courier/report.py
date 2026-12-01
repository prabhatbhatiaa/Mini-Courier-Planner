import json
from dataclasses import asdict
from pathlib import Path

from .models import TripPlan


def format_plan_text(plan: TripPlan, show_all: bool = False) -> str:
    """Format a human-readable summary of the trip plan for terminal & file output."""
    lines = [
        f"=== COURIER TRIP PLAN ({plan.dataset_name.upper()}) ===",
        f"Mode             : {plan.mode}",
        f"Vehicle Capacity : {plan.capacity_kg:.1f} kg",
        f"Loaded Weight    : {plan.total_weight_kg:.2f} kg",
        f"Total Value      : {plan.total_value:.2f}",
        f"DP Table Size    : {plan.dp_table_shape[0]} x {plan.dp_table_shape[1]}",
        f"Route Stops ({len(plan.route_stops):2d}) : {' -> '.join(plan.route_stops) if plan.route_stops else 'None'}",
        f"Full Path        : {' -> '.join(plan.full_path)}",
        f"Total Distance   : {plan.total_distance_km:.2f} km",
        f"Est. Trip Time   : {plan.estimated_time_min:.1f} min",
        f"Late Parcels     : {', '.join(plan.late_parcels) if plan.late_parcels else 'None'}",
        "",
        "--- Selected Parcels (Loading Order: Last-In First-Out / Reverse Stop) ---",
        f"{'ID':<8} {'Dest':<6} {'Weight':>7} {'Prio':>5} {'Deadline':>9} {'Value':>7}",
    ]

    stop_rank = {stop: idx for idx, stop in enumerate(plan.route_stops)}
    # Load last-stop parcels first so earliest-stop parcels sit near the door
    loading_order = sorted(
        plan.selected_parcels,
        key=lambda p: -stop_rank.get(p.destination, 0),
    )

    display_sel = loading_order if show_all else loading_order[:15]
    for p in display_sel:
        lines.append(
            f"{p.parcel_id:<8} {p.destination:<6} {p.weight_kg:>6.1f}kg "
            f"{p.priority:>5} {p.deadline_min:>7}m {p.value:>7.1f}"
        )
    if not show_all and len(loading_order) > 15:
        lines.append(f"... ({len(loading_order) - 15} more selected parcels)")

    lines.append("")
    lines.append(f"--- Deferred Parcels ({len(plan.deferred_parcels)}) ---")
    display_def = plan.deferred_parcels if show_all else plan.deferred_parcels[:10]
    for p in display_def:
        lines.append(
            f"{p.parcel_id:<8} {p.destination:<6} {p.weight_kg:>6.1f}kg "
            f"{p.priority:>5} {p.deadline_min:>7}m {p.value:>7.1f}"
        )
    if not show_all and len(plan.deferred_parcels) > 10:
        lines.append(f"... ({len(plan.deferred_parcels) - 10} more deferred parcels)")

    lines.append("")
    lines.append("--- Stage Timings (ms) ---")
    for stage, ms in plan.timings_ms.items():
        lines.append(f"  {stage:<14}: {ms:.3f} ms")

    return "\n".join(lines)


def save_plan_outputs(plan: TripPlan, out_dir: Path, show_all: bool = False) -> None:
    """Write plan.txt and plan.json to the output directory."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "plan.txt").write_text(
        format_plan_text(plan, show_all=show_all), encoding="utf-8"
    )
    (out_dir / "plan.json").write_text(
        json.dumps(asdict(plan), indent=2), encoding="utf-8"
    )
