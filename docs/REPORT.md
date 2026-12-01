# Phase 5: Final Report & Viva Reference

**Student:** Prabhat Bhatia  
**Roll No:** 2501410006  
**Programme:** B.Tech CSE – Cyber Security, Semester III, Section A  
**Course:** Design & Analysis of Algorithms (`ETCCDA302`)

---

## 1. System Architecture
The Mini-Courier Planner connects four algorithmic modules in `courier/planner.py`:
1. **Merge Sort (`courier/sorting.py`):** Orders parcels by `(deadline_min, -priority, parcel_id)`.
2. **0/1 Knapsack DP (`courier/knapsack.py`):** Builds a $(n+1) \times (2W+1)$ DP table to maximize total utility value within vehicle capacity $W$ (kg), then backtracks to separate `selected_parcels` from `deferred_parcels` and exports `dp_table.csv`.
3. **Dijkstra's Algorithm (`courier/graph.py`):** Computes all-pairs shortest distances and predecessor trees among the depot and selected stops.
4. **Nearest-Neighbor TSP (`courier/routing.py`):** Orders stops greedily (either by pure distance or `deadline_aware` penalty) and expands the sequence into the full junction-by-junction road path.
5. **Loading Order (`courier/report.py`):** Lists selected parcels in reverse stop order (LIFO) so parcels for the first stop are loaded last and sit closest to the van door.

## 2. Complexity Summary
| Component | Time Complexity | Space Complexity |
|---|---|---|
| Merge Sort | $O(n \log n)$ | $O(n)$ |
| Quick Sort (benchmark) | $O(n \log n)$ avg, $O(n^2)$ worst | $O(\log n)$ |
| 0/1 Knapsack DP | $O(n \cdot 2W)$ | $O(n \cdot 2W)$ |
| Dijkstra (per source) | $O((V + E) \log V)$ | $O(V)$ |
| Nearest-Neighbor TSP | $O(k^2)$ | $O(k)$ |

## 3. Evidence & Verification
- **Unit Tests:** `python -m unittest -v` verifies sorting parity, knapsack optimality & capacity constraints, Dijkstra shortest paths, TSP round-trip validity, and the end-to-end pipeline (`docs/screenshots/04_unit_tests.png`).
- **Route Maps & Packing Charts:** Generated in `outputs/small/`, `outputs/medium/`, and `outputs/large/`.
- **Benchmarks:** `benchmarks/benchmark.py` records CSVs and plots in `outputs/benchmarks/` comparing Merge Sort vs. Quick Sort, Knapsack scaling, TSP scaling, and stage-wise pipeline timings.

## 4. Limitations & Future Optimizations
- **Single-trip scope:** Parcels that do not fit are deferred; a multi-trip scheduler could dispatch a second round.
- **Knapsack space:** The full 2D DP table is kept to allow backtracking and CSV export; if only the maximum value were needed, space could be reduced to $O(W)$.
- **TSP optimality:** Nearest-Neighbor is a greedy heuristic; adding a **2-opt** local search pass would further reduce route distance at $O(k^2)$ per pass.
