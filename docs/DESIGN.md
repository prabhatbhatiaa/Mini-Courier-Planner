# Phase 1: Courier Problem Design & Algorithm Selection

**Student:** Prabhat Bhatia (Roll No: 2501410006)  
**Course:** Design & Analysis of Algorithms (`ETCCDA302`)

## 1. Problem Formulation
Given a set of customer parcels $P = \{p_1, p_2, \dots, p_n\}$ and a weighted undirected road network $G = (V, E)$ with a designated depot $D \in V$, the goal is to:
1. Prioritize parcels by delivery deadline and urgency.
2. Select an optimal subset of parcels $S \subseteq P$ whose total weight does not exceed vehicle capacity $W$, maximizing total utility value.
3. Determine shortest paths between all selected delivery stops and the depot.
4. Construct an ordered round-trip delivery route starting and ending at $D$.

## 2. Data Design
- **Parcel (`courier/models.py`):** `parcel_id`, `destination` (node ID), `weight_kg`, `priority` (1–5), `deadline_min`, and computed `value`.
- **Graph (`data/*/graph.json`):** `nodes` (`id`, `name`, `x`, `y`, `is_depot`) and `edges` (`source`, `target`, `distance_km`), stored in memory as an adjacency list (`Dict[str, List[Tuple[str, float]]]`).

## 3. Algorithm Selection & Justification
| Stage | Chosen Algorithm | Time Complexity | Why Selected |
|---|---|---|---|
| **Prioritization** | **Merge Sort** | $O(n \log n)$ worst-case | Guaranteed $O(n \log n)$ performance and **stability**, preserving tie-breaking order across equal deadlines/priorities. Quick Sort is also implemented for comparison. |
| **Box Filling** | **0/1 Knapsack (Bottom-Up DP)** | $O(n \cdot W_u)$ | Guarantees optimal subset selection for indivisible parcels. Weights are scaled by $2\times$ ($0.5\text{ kg}$ units) so fractional weights map cleanly to integer DP indices. |
| **Shortest Paths** | **Dijkstra's Algorithm (Min-Heap)** | $O((V + E) \log V)$ | Road distances are strictly non-negative, making binary-heap Dijkstra optimal and fast for sparse road graphs. |
| **Route Ordering** | **Nearest-Neighbor TSP Heuristic** | $O(k^2)$ for $k$ stops | Exact TSP is $O(k!)$ or $O(k^2 2^k)$, which becomes infeasible as stops grow. Nearest-Neighbor (with optional deadline-awareness) produces fast, practical routes. |
