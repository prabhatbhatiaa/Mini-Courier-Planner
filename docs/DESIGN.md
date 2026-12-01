# Phase 1: Problem Design & Algorithm Choices

**Student:** Prabhat Bhatia (Roll No: 2501410006)  
**Course:** Design & Analysis of Algorithms (`ETCCDA302`)

## 1. Problem Overview
A local courier van starts at a central depot, has a fixed weight limit $W$ (in kg), and has a backlog of parcels waiting to go out. Each parcel has a destination on the city road map, a weight, a priority rating (1 to 5), and a delivery deadline in minutes.

Because we can only carry so much weight in one trip, the planner has to answer three questions in order:
1. Which parcels are most urgent?
2. Which combination of parcels gives the best overall value without overloading the van?
3. What is the shortest practical route to drop them all off and return to the depot?

## 2. Data Representation
- **Parcels (`courier/models.py`):** Stored as `Parcel` dataclasses loaded from `parcels.csv`. Each parcel gets a utility score (`value`) based on its priority and how tight its deadline is.
- **Road Network (`data/*/graph.json`):** Modeled as an undirected weighted graph where nodes are junctions/customers (with `(x, y)` coordinates for plotting) and edges are roads with distances in km. In code, `RoadGraph` keeps an adjacency list (`Dict[str, List[Tuple[str, float]]]`) so Dijkstra only scans actual neighbors.

## 3. Why These Algorithms?
- **Merge Sort over Quick Sort for the main pipeline:** Both run in $O(n \log n)$ on average, but Merge Sort is *stable* and stays $O(n \log n)$ even on awkward inputs. Stability matters when two parcels share the same deadline—their relative priority/ID order stays intact. Quick Sort is still included in `sorting.py` so we can compare both in `benchmark.py`.
- **0/1 Knapsack (Bottom-Up DP) for box filling:** Parcels are indivisible—you either load a box or leave it for the next trip—so greedy fractional knapsack doesn't apply. Since parcel weights come in `0.5 kg` steps (e.g., `1.5`, `2.5`), multiplying weights and capacity by 2 turns everything into clean integer table indices.
- **Dijkstra's Algorithm for road distances:** All road lengths are positive, so binary-heap Dijkstra finds exact shortest paths from the depot and between stops in $O((V + E) \log V)$ time.
- **Nearest-Neighbor TSP for stop ordering:** Finding the absolute shortest tour across $k$ stops is NP-hard ($O(k^2 2^k)$ with Held-Karp DP), which blows up quickly on the 50-stop `large` dataset. Nearest-Neighbor runs in $O(k^2)$ and easily supports a `deadline_aware` penalty so urgent stops aren't pushed to the end of the trip.
