from pathlib import Path
from typing import Dict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .graph import RoadGraph
from .models import TripPlan


def plot_route_map(graph: RoadGraph, plan: TripPlan, out_path: Path) -> None:
    """Render the road network and numbered delivery route as a clean PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11, 8.5), dpi=140)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    show_labels = len(graph.nodes) <= 25
    stop_order: Dict[str, int] = {
        nid: idx for idx, nid in enumerate(plan.route_stops, start=1)
    }

    # 1. Draw base road network
    for edge in graph.edges:
        u = graph.nodes[edge.source]
        v = graph.nodes[edge.target]
        ax.plot([u.x, v.x], [u.y, v.y], color="#D3D3D3", linewidth=1.2, zorder=1)
        if show_labels:
            mx, my = (u.x + v.x) / 2, (u.y + v.y) / 2
            w_txt = f"{edge.distance_km:g}"
            ax.text(
                mx,
                my,
                w_txt,
                fontsize=8,
                color="#666666",
                ha="center",
                va="center",
                bbox=dict(boxstyle="round,pad=0.1", facecolor="white", edgecolor="none", alpha=0.8),
                zorder=2,
            )

    # 2. Draw blue route arrows along the full path
    for u_id, v_id in zip(plan.full_path, plan.full_path[1:]):
        u = graph.nodes[u_id]
        v = graph.nodes[v_id]
        ax.annotate(
            "",
            xy=(v.x, v.y),
            xytext=(u.x, u.y),
            arrowprops=dict(
                arrowstyle="-|>,head_length=0.6,head_width=0.35",
                color="#1976D2",
                lw=2.1,
                shrinkA=10,
                shrinkB=10,
            ),
            zorder=3,
        )

    # 3. Plot nodes (junctions, stops, depot)
    for nid, node in graph.nodes.items():
        if node.is_depot:
            ax.scatter(
                node.x, node.y, s=260, marker="s", color="#F26B21", zorder=5
            )
        elif nid in stop_order:
            ax.scatter(
                node.x, node.y, s=280, marker="o", color="#1976D2", zorder=5
            )
            ax.text(
                node.x,
                node.y,
                str(stop_order[nid]),
                color="white",
                fontsize=9,
                fontweight="bold",
                ha="center",
                va="center",
                zorder=6,
            )
        else:
            ax.scatter(
                node.x,
                node.y,
                s=55,
                marker="o",
                facecolor="white",
                edgecolor="#555555",
                linewidth=1.1,
                zorder=4,
            )

        if show_labels:
            ax.text(
                node.x,
                node.y - 0.22,
                f"{node.node_id}  {node.name}",
                fontsize=9,
                color="#222222",
                ha="center",
                va="top",
                zorder=6,
            )

    # Styling & axes
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)

    ax.set_xlabel("x (km)", fontsize=11, color="#555555")
    ax.set_ylabel("y (km)", fontsize=11, color="#555555")
    ax.tick_params(colors="#555555", labelsize=9)
    ax.margins(0.12)

    ax.set_title(
        f"Delivery route: {plan.total_distance_km:.2f} km, "
        f"{len(plan.route_stops)} stops ({plan.mode})",
        loc="left",
        fontsize=13,
        color="#222222",
        pad=14,
    )

    legend_handles = [
        Line2D([0], [0], marker="o", color="w", label="other junction",
               markerfacecolor="white", markeredgecolor="#555555", markersize=8),
        Line2D([0], [0], marker="o", color="w", label="delivery stop (number = visit order)",
               markerfacecolor="#1976D2", markersize=11),
        Line2D([0], [0], marker="s", color="w", label="depot",
               markerfacecolor="#F26B21", markersize=10),
    ]
    ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.07),
        ncol=3,
        frameon=False,
        fontsize=9.5,
    )

    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight", dpi=140)
    plt.close(fig)


def plot_packing_plan(plan: TripPlan, out_path: Path) -> None:
    """Plot selected vs deferred parcels by weight and utility value."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=130)

    parcels = plan.selected_parcels[:15]
    if not parcels:
        plt.close(fig)
        return

    ids = [f"{p.parcel_id}\n({p.destination})" for p in parcels]
    weights = [p.weight_kg for p in parcels]
    values = [p.value for p in parcels]

    x = range(len(parcels))
    bars = ax.bar(x, weights, color="#1976D2", alpha=0.88, label="Weight (kg)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(ids, fontsize=8)
    ax.set_ylabel("Weight (kg)")
    ax.set_title(
        f"Packing Plan ({plan.dataset_name}): "
        f"{plan.total_weight_kg:.1f}/{plan.capacity_kg:.1f} kg loaded "
        f"({len(plan.selected_parcels)} selected, {len(plan.deferred_parcels)} deferred)",
        fontsize=11,
    )

    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.08,
            f"v={val:.0f}",
            ha="center",
            va="bottom",
            fontsize=7.5,
            color="#333333",
        )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight", dpi=130)
    plt.close(fig)
