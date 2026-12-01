# Phase 5: Final Report & Implementation Notes

**Student:** Prabhat Bhatia  
**Roll No:** 2501410006  
**Programme:** B.Tech CSE – Cyber Security, Semester III, Section A  
**Course:** Design & Analysis of Algorithms (`ETCCDA302`)

---

## 1. End-to-End Flow
All four stages are wired together in `courier/planner.py`:
1. **Load & Score:** Reads `graph.json` and `parcels.csv`, assigning each parcel a utility score (`priority * 10 + urgency_bonus`).
2. **Sort:** `merge_sort` orders parcels by `(deadline_min, -priority, parcel_id)`.
3. **Pack:** `solve_knapsack` builds the DP table over `0.5 kg` weight units, backtracks to separate `selected_parcels` from `deferred_parcels`, and writes `dp_table.csv`.
4. **Route:** `compute_distance_matrix` runs Dijkstra from the depot and each selected stop. `nearest_neighbor_tsp` orders the stops, and `expand_full_route` stitches the intermediate road junctions back in for the complete round trip.
5. **Loading Order:** `report.py` reverses the delivery stop order when printing the packing list—last stop loaded first, first stop loaded last—so the driver doesn't have to dig behind later boxes.

## 2. Observed Results
Running `python -m courier demo` produces:
- **Small (`15 kg` cap):** 6 parcels loaded (`15.0/15.0 kg`), 6 stops, `22.70 km` total route.
- **Medium (`40 kg` cap):** 23 parcels loaded (`40.0/40.0 kg`), 17 stops, `150.20 km` total route.
- **Large (`100 kg` cap):** 64 parcels loaded (`100.0/100.0 kg`), 50 stops, `646.44 km` total route.

All 6 unit tests in `tests/test_courier.py` pass, verifying sorting parity, knapsack capacity/optimality, Dijkstra path reconstruction, TSP round-trip validity, and the full pipeline.

## 3. Complexity Summary
| Stage | Time | Space | Notes |
|---|---|---|---|
| Merge Sort | $O(n \log n)$ | $O(n)$ | Guaranteed worst-case bound |
| Quick Sort | $O(n \log n)$ avg | $O(\log n)$ | Benchmarked against Merge Sort |
| 0/1 Knapsack DP | $O(n \cdot 2W)$ | $O(n \cdot 2W)$ | Full table kept for backtracking & CSV export |
| Dijkstra (per source) | $O((V + E) \log V)$ | $O(V)$ | Uses `heapq` min-heap |
| Nearest-Neighbor TSP | $O(k^2)$ | $O(k)$ | $k$ = unique selected stops |

## 4. Possible Improvements
- **2-opt refinement:** Running a quick 2-opt swap pass after Nearest-Neighbor would untangle crossing route segments in `distance` mode without much extra runtime.
- **Multi-trip dispatch:** Instead of leaving `deferred_parcels` behind, the pipeline could loop on the remaining parcels to schedule a second van or second trip.
- **1D DP array:** If we didn't need to export the full DP table or backtrack directly from it, a rolling 1D array would cut Knapsack memory to $O(W)$.
