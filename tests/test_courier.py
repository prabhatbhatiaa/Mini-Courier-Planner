import unittest
from pathlib import Path

from courier.graph import RoadGraph
from courier.knapsack import compute_parcel_value, solve_knapsack
from courier.models import Node, Parcel
from courier.planner import run_planning_pipeline
from courier.routing import compute_distance_matrix, expand_full_route, nearest_neighbor_tsp
from courier.sorting import merge_sort, parcel_priority_key, quick_sort


class TestSorting(unittest.TestCase):
    def setUp(self) -> None:
        self.parcels = [
            Parcel("P1", "A", 2.0, 2, 60),
            Parcel("P2", "B", 1.5, 5, 30),
            Parcel("P3", "C", 3.0, 4, 30),
            Parcel("P4", "D", 1.0, 1, 90),
        ]

    def test_merge_sort_and_quick_sort_match(self) -> None:
        ms = merge_sort(self.parcels, parcel_priority_key)
        qs = quick_sort(self.parcels, parcel_priority_key)
        self.assertEqual([p.parcel_id for p in ms], ["P2", "P3", "P1", "P4"])
        self.assertEqual([p.parcel_id for p in qs], ["P2", "P3", "P1", "P4"])


class TestKnapsack(unittest.TestCase):
    def test_optimal_selection_respects_capacity(self) -> None:
        items = [
            Parcel("P1", "A", 3.0, 3, 50, value=30.0),
            Parcel("P2", "B", 2.0, 4, 40, value=40.0),
            Parcel("P3", "C", 2.0, 5, 30, value=50.0),
        ]
        selected, deferred, dp = solve_knapsack(items, capacity_kg=4.0)
        self.assertEqual({p.parcel_id for p in selected}, {"P2", "P3"})
        self.assertEqual([p.parcel_id for p in deferred], ["P1"])
        self.assertEqual(dp[-1][-1], 90.0)
        self.assertLessEqual(sum(p.weight_kg for p in selected), 4.0)

    def test_value_increases_with_priority(self) -> None:
        low = compute_parcel_value(Parcel("A", "X", 1.0, 1, 60))
        high = compute_parcel_value(Parcel("B", "X", 1.0, 5, 60))
        self.assertGreater(high, low)


class TestGraphAndRouting(unittest.TestCase):
    def setUp(self) -> None:
        self.g = RoadGraph()
        for nid, x, y, depot in [("D", 0, 0, True), ("A", 1, 0, False), ("B", 2, 0, False), ("C", 1, 1, False)]:
            self.g.add_node(Node(nid, nid, x, y, depot))
        self.g.add_edge("D", "A", 2.0)
        self.g.add_edge("A", "B", 2.0)
        self.g.add_edge("D", "C", 1.5)
        self.g.add_edge("C", "B", 1.5)

    def test_dijkstra_finds_shortest_path(self) -> None:
        dist, prev = self.g.dijkstra("D")
        self.assertAlmostEqual(dist["B"], 3.0)
        self.assertEqual(self.g.reconstruct_path(prev, "D", "B"), ["D", "C", "B"])

    def test_tsp_visits_all_stops_and_returns_to_depot(self) -> None:
        stops = ["A", "B"]
        dists, paths = compute_distance_matrix(self.g, ["D", "A", "B"])
        order = nearest_neighbor_tsp("D", stops, dists, mode="distance")
        self.assertEqual(set(order), {"A", "B"})
        full_path, total_km = expand_full_route("D", order, paths, dists)
        self.assertEqual(full_path[0], "D")
        self.assertEqual(full_path[-1], "D")
        self.assertGreater(total_km, 0.0)


class TestEndToEndPipeline(unittest.TestCase):
    def test_small_dataset_pipeline(self) -> None:
        data_dir = Path(__file__).resolve().parent.parent / "data" / "small"
        plan, _ = run_planning_pipeline(data_dir=data_dir, capacity_kg=15.0)
        self.assertLessEqual(plan.total_weight_kg, 15.0)
        self.assertEqual(plan.full_path[0], "D")
        self.assertEqual(plan.full_path[-1], "D")
        self.assertGreater(len(plan.selected_parcels), 0)


if __name__ == "__main__":
    unittest.main()
