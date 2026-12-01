import csv
import random
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from courier.graph import RoadGraph
from courier.knapsack import solve_knapsack
from courier.models import Node, Parcel
from courier.planner import run_planning_pipeline
from courier.routing import compute_distance_matrix, nearest_neighbor_tsp
from courier.sorting import merge_sort, parcel_priority_key, quick_sort


def _make_parcels(n: int, seed: int = 7) -> list[Parcel]:
    rng = random.Random(seed)
    return [
        Parcel(
            parcel_id=f"P{i:04d}",
            destination=f"N{rng.randint(1, 20)}",
            weight_kg=rng.choice([1.0, 1.5, 2.0, 2.5, 3.0, 4.0]),
            priority=rng.randint(1, 5),
            deadline_min=rng.randint(20, 180),
            value=float(rng.randint(10, 60)),
        )
        for i in range(n)
    ]


def benchmark_sorting(out_dir: Path) -> None:
    sizes = [100, 500, 1000, 2500, 5000]
    rows = []
    for n in sizes:
        items = _make_parcels(n)
        t0 = time.perf_counter()
        merge_sort(items, parcel_priority_key)
        ms_time = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        quick_sort(items, parcel_priority_key)
        qs_time = (time.perf_counter() - t0) * 1000.0
        rows.append((n, round(ms_time, 3), round(qs_time, 3)))

    with (out_dir / "sorting.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n", "merge_sort_ms", "quick_sort_ms"])
        w.writerows(rows)

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=130)
    ax.plot([r[0] for r in rows], [r[1] for r in rows], marker="o", label="Merge Sort O(n log n)")
    ax.plot([r[0] for r in rows], [r[2] for r in rows], marker="s", label="Quick Sort O(n log n) avg")
    ax.set_xlabel("Number of Parcels (n)")
    ax.set_ylabel("Runtime (ms)")
    ax.set_title("Sorting Runtime Comparison")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(out_dir / "sorting.png", dpi=130)
    plt.close(fig)


def benchmark_knapsack(out_dir: Path) -> None:
    configs = [(10, 15), (25, 30), (50, 50), (100, 75), (200, 100)]
    rows = []
    for n, cap in configs:
        items = _make_parcels(n)
        t0 = time.perf_counter()
        solve_knapsack(items, capacity_kg=float(cap))
        ms = (time.perf_counter() - t0) * 1000.0
        rows.append((n, cap, round(ms, 3)))

    with (out_dir / "knapsack.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n_parcels", "capacity_kg", "runtime_ms"])
        w.writerows(rows)

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=130)
    ax.plot([f"n={r[0]}\nW={r[1]}" for r in rows], [r[2] for r in rows], marker="o", color="#F26B21")
    ax.set_ylabel("Runtime (ms)")
    ax.set_title("0/1 Knapsack DP Scaling O(n * W)")
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(out_dir / "knapsack.png", dpi=130)
    plt.close(fig)


def benchmark_pipeline(out_dir: Path) -> None:
    configs = [
        ("small", ROOT / "data" / "small", 15.0),
        ("medium", ROOT / "data" / "medium", 40.0),
        ("large", ROOT / "data" / "large", 100.0),
    ]
    rows = []
    for name, ddir, cap in configs:
        plan, _ = run_planning_pipeline(ddir, capacity_kg=cap)
        t = plan.timings_ms
        rows.append((name, t["sorting_ms"], t["knapsack_ms"], t["dijkstra_ms"], t["routing_ms"]))

    with (out_dir / "pipeline.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "sorting_ms", "knapsack_ms", "dijkstra_ms", "routing_ms"])
        w.writerows(rows)

    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=130)
    names = [r[0] for r in rows]
    sort_t = [r[1] for r in rows]
    knap_t = [r[2] for r in rows]
    dijk_t = [r[3] for r in rows]
    tsp_t = [r[4] for r in rows]

    x = range(len(names))
    ax.bar(x, sort_t, label="Sorting")
    ax.bar(x, knap_t, bottom=sort_t, label="Knapsack DP")
    b2 = [s + k for s, k in zip(sort_t, knap_t)]
    ax.bar(x, dijk_t, bottom=b2, label="Dijkstra")
    b3 = [b + d for b, d in zip(b2, dijk_t)]
    ax.bar(x, tsp_t, bottom=b3, label="TSP Heuristic")

    ax.set_xticks(list(x))
    ax.set_xticklabels(names)
    ax.set_ylabel("Runtime (ms)")
    ax.set_title("End-to-End Pipeline Stage Breakdown")
    ax.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "pipeline_stages.png", dpi=130)
    plt.close(fig)


def benchmark_tsp(out_dir: Path) -> None:
    stop_counts = [5, 10, 20, 35, 50]
    rows = []
    rng = random.Random(11)
    g = RoadGraph()
    g.add_node(Node("N0", "Depot", 0, 0, True))
    for i in range(1, 55):
        g.add_node(Node(f"N{i}", f"S{i}", rng.uniform(1, 20), rng.uniform(1, 20), False))
        g.add_edge("N0", f"N{i}", rng.uniform(1.0, 15.0))
        if i > 1:
            g.add_edge(f"N{i-1}", f"N{i}", rng.uniform(1.0, 8.0))

    for k in stop_counts:
        stops = [f"N{i}" for i in range(1, k + 1)]
        dists, _ = compute_distance_matrix(g, ["N0"] + stops)
        t0 = time.perf_counter()
        nearest_neighbor_tsp("N0", stops, dists, mode="distance")
        ms = (time.perf_counter() - t0) * 1000.0
        rows.append((k, round(ms, 4)))

    with (out_dir / "tsp.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["stops", "tsp_ms"])
        w.writerows(rows)

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=130)
    ax.plot([r[0] for r in rows], [r[1] for r in rows], marker="o", color="#1976D2")
    ax.set_xlabel("Number of Delivery Stops (k)")
    ax.set_ylabel("Runtime (ms)")
    ax.set_title("Nearest-Neighbor TSP Runtime O(k^2)")
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(out_dir / "tsp_runtime.png", dpi=130)
    plt.close(fig)


def main() -> None:
    out_dir = ROOT / "outputs" / "benchmarks"
    out_dir.mkdir(parents=True, exist_ok=True)
    benchmark_sorting(out_dir)
    benchmark_knapsack(out_dir)
    benchmark_pipeline(out_dir)
    benchmark_tsp(out_dir)
    print(f"Benchmarks complete. CSVs and charts saved to {out_dir}")


if __name__ == "__main__":
    main()
