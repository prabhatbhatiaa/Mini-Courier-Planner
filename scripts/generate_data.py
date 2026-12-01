import csv
import json
import math
import random
from pathlib import Path


def _write_dataset(out_dir: Path, nodes: list, edges: list, parcels: list) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "graph.json").write_text(
        json.dumps({"nodes": nodes, "edges": edges}, indent=2), encoding="utf-8"
    )
    with (out_dir / "parcels.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["parcel_id", "destination", "weight_kg", "priority", "deadline_min"])
        writer.writerows(parcels)


def build_small_dataset(out_dir: Path) -> None:
    """10-node city map with 19 roads and 12 parcels."""
    nodes = [
        {"id": "D", "name": "Depot", "x": 0.0, "y": 0.0, "is_depot": True},
        {"id": "A", "name": "Market", "x": 1.8, "y": 1.2, "is_depot": False},
        {"id": "B", "name": "Library", "x": 3.6, "y": 0.4, "is_depot": False},
        {"id": "C", "name": "Hospital", "x": 5.4, "y": 1.6, "is_depot": False},
        {"id": "E", "name": "College", "x": 1.0, "y": 3.2, "is_depot": False},
        {"id": "F", "name": "Mall", "x": 3.2, "y": 2.8, "is_depot": False},
        {"id": "G", "name": "Station", "x": 5.0, "y": 3.8, "is_depot": False},
        {"id": "H", "name": "Park", "x": 2.2, "y": 5.0, "is_depot": False},
        {"id": "I", "name": "Tech Hub", "x": 4.2, "y": 5.4, "is_depot": False},
        {"id": "J", "name": "Stadium", "x": 6.4, "y": 5.0, "is_depot": False},
    ]
    edges = [
        {"source": "D", "target": "A", "distance_km": 2.4},
        {"source": "D", "target": "B", "distance_km": 4.0},
        {"source": "D", "target": "E", "distance_km": 3.6},
        {"source": "A", "target": "B", "distance_km": 2.2},
        {"source": "A", "target": "E", "distance_km": 2.3},
        {"source": "A", "target": "F", "distance_km": 2.3},
        {"source": "B", "target": "C", "distance_km": 2.4},
        {"source": "B", "target": "F", "distance_km": 2.6},
        {"source": "C", "target": "F", "distance_km": 2.7},
        {"source": "C", "target": "G", "distance_km": 2.5},
        {"source": "E", "target": "F", "distance_km": 2.4},
        {"source": "E", "target": "H", "distance_km": 2.4},
        {"source": "F", "target": "G", "distance_km": 2.2},
        {"source": "F", "target": "H", "distance_km": 2.6},
        {"source": "F", "target": "I", "distance_km": 3.0},
        {"source": "G", "target": "I", "distance_km": 2.0},
        {"source": "G", "target": "J", "distance_km": 2.0},
        {"source": "H", "target": "I", "distance_km": 2.2},
        {"source": "I", "target": "J", "distance_km": 2.5},
    ]
    parcels = [
        ["P01", "A", 2.5, 5, 25],
        ["P02", "C", 3.0, 5, 35],
        ["P03", "J", 2.0, 4, 45],
        ["P04", "H", 3.5, 4, 55],
        ["P05", "E", 2.0, 5, 65],
        ["P06", "B", 4.0, 2, 90],
        ["P07", "F", 3.5, 3, 80],
        ["P08", "G", 4.5, 2, 100],
        ["P09", "I", 2.0, 4, 50],
        ["P10", "A", 1.5, 3, 70],
        ["P11", "C", 5.0, 1, 120],
        ["P12", "H", 2.5, 2, 95],
    ]
    _write_dataset(out_dir, nodes, edges, parcels)


def build_random_dataset(
    out_dir: Path, num_nodes: int, num_parcels: int, seed: int
) -> None:
    """Generate a connected planar-like road network and synthetic parcels."""
    rng = random.Random(seed)
    area = math.sqrt(num_nodes) * 3.5
    nodes = [{"id": "N0", "name": "Depot", "x": 0.0, "y": 0.0, "is_depot": True}]
    for i in range(1, num_nodes):
        nodes.append(
            {
                "id": f"N{i}",
                "name": f"Stop-{i}",
                "x": round(rng.uniform(0.5, area), 2),
                "y": round(rng.uniform(0.5, area), 2),
                "is_depot": False,
            }
        )

    edge_set = set()
    edges = []

    def add_edge(u_idx: int, v_idx: int) -> None:
        a, b = min(u_idx, v_idx), max(u_idx, v_idx)
        if a == b or (a, b) in edge_set:
            return
        edge_set.add((a, b))
        dx = nodes[a]["x"] - nodes[b]["x"]
        dy = nodes[a]["y"] - nodes[b]["y"]
        dist = round(max(0.5, math.hypot(dx, dy) * rng.uniform(1.02, 1.18)), 2)
        edges.append({"source": nodes[a]["id"], "target": nodes[b]["id"], "distance_km": dist})

    # Connect each node to its 2-3 nearest neighbors for a realistic connected graph
    for i in range(num_nodes):
        dists = []
        for j in range(num_nodes):
            if i == j:
                continue
            d = math.hypot(nodes[i]["x"] - nodes[j]["x"], nodes[i]["y"] - nodes[j]["y"])
            dists.append((d, j))
        dists.sort()
        for _, j in dists[:3]:
            add_edge(i, j)

    # Ensure spanning connectivity from N0
    for i in range(1, num_nodes):
        if not any(e["source"] == f"N{i}" or e["target"] == f"N{i}" for e in edges):
            add_edge(0, i)

    parcels = []
    for idx in range(1, num_parcels + 1):
        dest = f"N{rng.randint(1, num_nodes - 1)}"
        weight = rng.choice([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0])
        prio = rng.randint(1, 5)
        deadline = rng.randint(25, 180)
        parcels.append([f"P{idx:03d}", dest, weight, prio, deadline])

    _write_dataset(out_dir, nodes, edges, parcels)


def main() -> None:
    root = Path(__file__).resolve().parent.parent / "data"
    build_small_dataset(root / "small")
    build_random_dataset(root / "medium", num_nodes=40, num_parcels=50, seed=42)
    build_random_dataset(root / "large", num_nodes=200, num_parcels=250, seed=99)
    print("Generated small, medium, and large datasets in data/.")


if __name__ == "__main__":
    main()
