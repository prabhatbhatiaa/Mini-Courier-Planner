from typing import Dict, List, Tuple

from .graph import RoadGraph


def compute_distance_matrix(
    graph: RoadGraph, stops: List[str]
) -> Tuple[Dict[Tuple[str, str], float], Dict[Tuple[str, str], List[str]]]:
    """Run Dijkstra from each relevant node to build all-pairs shortest paths."""
    dists: Dict[Tuple[str, str], float] = {}
    paths: Dict[Tuple[str, str], List[str]] = {}

    for src in stops:
        d_map, prev = graph.dijkstra(src)
        for dst in stops:
            dists[(src, dst)] = d_map.get(dst, float("inf"))
            paths[(src, dst)] = graph.reconstruct_path(prev, src, dst)

    return dists, paths


def nearest_neighbor_tsp(
    depot: str,
    stops: List[str],
    dists: Dict[Tuple[str, str], float],
    stop_deadlines: Dict[str, int] | None = None,
    mode: str = "distance",
    speed_kmh: float = 25.0,
) -> List[str]:
    """
    Nearest-Neighbor TSP approximation: O(k^2) for k delivery stops.
    In 'deadline' mode, penalizes choices that would make urgent stops late.
    """
    unvisited = list(dict.fromkeys(s for s in stops if s != depot))
    route: List[str] = []
    curr = depot
    elapsed_min = 0.0

    while unvisited:
        best_next = None
        best_score = float("inf")

        for cand in unvisited:
            d = dists[(curr, cand)]
            if mode == "deadline" and stop_deadlines:
                travel_min = (d / speed_kmh) * 60.0
                arrival = elapsed_min + travel_min
                deadline = stop_deadlines.get(cand, 9999)
                lateness = max(0.0, arrival - deadline)
                # Balance distance with deadline urgency
                score = d + lateness * 0.5 + (deadline * 0.02)
            else:
                score = d

            if score < best_score:
                best_score = score
                best_next = cand

        assert best_next is not None
        d_chosen = dists[(curr, best_next)]
        elapsed_min += (d_chosen / speed_kmh) * 60.0 + 3.0
        route.append(best_next)
        unvisited.remove(best_next)
        curr = best_next

    return route


def expand_full_route(
    depot: str,
    stops_order: List[str],
    paths: Dict[Tuple[str, str], List[str]],
    dists: Dict[Tuple[str, str], float],
) -> Tuple[List[str], float]:
    """Stitch shortest-path segments into a complete round-trip node sequence."""
    if not stops_order:
        return [depot], 0.0

    sequence = [depot] + stops_order + [depot]
    full_path: List[str] = [depot]
    total_dist = 0.0

    for u, v in zip(sequence, sequence[1:]):
        seg = paths[(u, v)]
        total_dist += dists[(u, v)]
        if seg:
            full_path.extend(seg[1:])

    return full_path, round(total_dist, 2)
