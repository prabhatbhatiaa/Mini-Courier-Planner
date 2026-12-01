import heapq
import json
from pathlib import Path
from typing import Dict, List, Tuple

from .models import Edge, Node


class RoadGraph:
    """Undirected weighted graph representing the delivery road network."""

    def __init__(self) -> None:
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.adj: Dict[str, List[Tuple[str, float]]] = {}
        self.depot_id: str = ""

    def add_node(self, node: Node) -> None:
        self.nodes[node.node_id] = node
        self.adj.setdefault(node.node_id, [])
        if node.is_depot:
            self.depot_id = node.node_id

    def add_edge(self, source: str, target: str, distance_km: float) -> None:
        self.edges.append(Edge(source, target, distance_km))
        self.adj[source].append((target, distance_km))
        self.adj[target].append((source, distance_km))

    @classmethod
    def from_json(cls, path: Path) -> "RoadGraph":
        data = json.loads(path.read_text(encoding="utf-8"))
        graph = cls()
        for n in data["nodes"]:
            graph.add_node(
                Node(
                    node_id=n["id"],
                    name=n["name"],
                    x=float(n["x"]),
                    y=float(n["y"]),
                    is_depot=bool(n.get("is_depot", False)),
                )
            )
        for e in data["edges"]:
            graph.add_edge(e["source"], e["target"], float(e["distance_km"]))
        return graph

    def dijkstra(self, source: str) -> Tuple[Dict[str, float], Dict[str, str]]:
        """
        Single-source shortest paths using a min-heap priority queue.
        Time complexity: O((V + E) log V), Space complexity: O(V).
        """
        dist: Dict[str, float] = {nid: float("inf") for nid in self.nodes}
        prev: Dict[str, str] = {}
        dist[source] = 0.0
        pq: List[Tuple[float, str]] = [(0.0, source)]

        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v, weight in self.adj[u]:
                nd = d + weight
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))

        return dist, prev

    @staticmethod
    def reconstruct_path(prev: Dict[str, str], source: str, target: str) -> List[str]:
        """Reconstruct node sequence from source to target using predecessor map."""
        if source == target:
            return [source]
        path: List[str] = []
        curr = target
        while curr != source:
            path.append(curr)
            if curr not in prev:
                return []
            curr = prev[curr]
        path.append(source)
        path.reverse()
        return path
