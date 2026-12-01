import csv
import time
from pathlib import Path
from typing import Dict, List, Tuple

from .graph import RoadGraph
from .knapsack import compute_parcel_value, export_dp_table, solve_knapsack
from .models import Parcel, TripPlan
from .routing import compute_distance_matrix, expand_full_route, nearest_neighbor_tsp
from .sorting import merge_sort, parcel_priority_key


def load_parcels(csv_path: Path) -> List[Parcel]:
    """Load parcels from CSV and compute each parcel's knapsack utility score."""
    parcels: List[Parcel] = []
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            p = Parcel(
                parcel_id=row["parcel_id"].strip(),
                destination=row["destination"].strip(),
                weight_kg=float(row["weight_kg"]),
                priority=int(row["priority"]),
                deadline_min=int(row["deadline_min"]),
            )
            parcels.append(
                Parcel(
                    parcel_id=p.parcel_id,
                    destination=p.destination,
                    weight_kg=p.weight_kg,
                    priority=p.priority,
                    deadline_min=p.deadline_min,
                    value=compute_parcel_value(p),
                )
            )
    return parcels


def run_planning_pipeline(
    data_dir: Path,
    capacity_kg: float = 15.0,
    speed_kmh: float = 25.0,
    service_min: float = 3.0,
    mode: str = "deadline_aware",
    out_dir: Path | None = None,
) -> Tuple[TripPlan, RoadGraph]:
    """Execute Phases 1-3: load data, sort, knapsack DP, Dijkstra, and TSP."""
    timings: Dict[str, float] = {}

    graph = RoadGraph.from_json(data_dir / "graph.json")
    parcels = load_parcels(data_dir / "parcels.csv")

    # Step 1: Merge Sort by deadline and priority
    t0 = time.perf_counter()
    sorted_parcels = merge_sort(parcels, key=parcel_priority_key)
    timings["sorting_ms"] = (time.perf_counter() - t0) * 1000.0

    # Step 2: 0/1 Knapsack DP for optimal box filling
    t0 = time.perf_counter()
    selected, deferred, dp = solve_knapsack(sorted_parcels, capacity_kg)
    timings["knapsack_ms"] = (time.perf_counter() - t0) * 1000.0

    if out_dir is not None:
        export_dp_table(dp, sorted_parcels, out_dir / "dp_table.csv")

    # Step 3: Dijkstra shortest paths between depot and selected stops
    unique_stops = list(dict.fromkeys(p.destination for p in selected))
    relevant_nodes = [graph.depot_id] + [s for s in unique_stops if s != graph.depot_id]

    t0 = time.perf_counter()
    dists, paths = compute_distance_matrix(graph, relevant_nodes)
    timings["dijkstra_ms"] = (time.perf_counter() - t0) * 1000.0

    # Compute earliest deadline per stop for deadline-aware routing
    stop_deadlines: Dict[str, int] = {}
    for p in selected:
        prev_d = stop_deadlines.get(p.destination, 9999)
        stop_deadlines[p.destination] = min(prev_d, p.deadline_min)

    # Step 4: Nearest-Neighbor TSP route approximation
    t0 = time.perf_counter()
    tsp_mode = "deadline" if "deadline" in mode else "distance"
    route_stops = nearest_neighbor_tsp(
        depot=graph.depot_id,
        stops=unique_stops,
        dists=dists,
        stop_deadlines=stop_deadlines,
        mode=tsp_mode,
        speed_kmh=speed_kmh,
    )
    full_path, total_dist = expand_full_route(graph.depot_id, route_stops, paths, dists)
    timings["routing_ms"] = (time.perf_counter() - t0) * 1000.0

    # Estimate arrival times and identify any late parcels
    late_parcels: List[str] = []
    elapsed = 0.0
    curr = graph.depot_id
    stop_arrival: Dict[str, float] = {}
    for nxt in route_stops:
        d = dists[(curr, nxt)]
        elapsed += (d / speed_kmh) * 60.0
        stop_arrival[nxt] = elapsed
        elapsed += service_min
        curr = nxt

    if route_stops:
        elapsed += (dists[(curr, graph.depot_id)] / speed_kmh) * 60.0

    for p in selected:
        if stop_arrival.get(p.destination, 0.0) > p.deadline_min:
            late_parcels.append(p.parcel_id)

    dp_shape = (len(dp), len(dp[0]) if dp else 0)

    plan = TripPlan(
        dataset_name=data_dir.name,
        mode=mode,
        capacity_kg=capacity_kg,
        sorted_parcels=sorted_parcels,
        selected_parcels=selected,
        deferred_parcels=deferred,
        total_weight_kg=round(sum(p.weight_kg for p in selected), 2),
        total_value=round(sum(p.value for p in selected), 2),
        route_stops=route_stops,
        full_path=full_path,
        total_distance_km=total_dist,
        estimated_time_min=round(elapsed, 1),
        late_parcels=late_parcels,
        dp_table_shape=dp_shape,
        timings_ms={k: round(v, 3) for k, v in timings.items()},
    )
    return plan, graph
