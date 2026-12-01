<h1 align="center">Mini Courier Planner</h1>
<p align="center">An integrated Python courier-planning prototype that prioritizes parcels, solves 0/1 Knapsack box filling via Dynamic Programming, computes shortest paths with Dijkstra's Algorithm, and generates a delivery route using Nearest-Neighbor TSP approximation.</p>

---

![Route map for the small dataset](outputs/small/route_map.png)

<details>
<summary><strong>Route Maps & Packing Plans (Small, Medium, Large)</strong></summary>

| Dataset | Route Map | Packing Plan |
|---|---|---|
| **Small** (10 nodes, 15 kg) | ![Small route map](outputs/small/route_map.png) | ![Small packing plan](outputs/small/packing_plan.png) |
| **Medium** (40 nodes, 40 kg) | ![Medium route map](outputs/medium/route_map.png) | ![Medium packing plan](outputs/medium/packing_plan.png) |
| **Large** (200 nodes, 100 kg) | ![Large route map](outputs/large/route_map.png) | ![Large packing plan](outputs/large/packing_plan.png) |

</details>

<details>
<summary><strong>Benchmark & Scaling Charts</strong></summary>

| Sorting | Knapsack DP |
|---|---|
| ![Sorting comparison](outputs/benchmarks/sorting.png) | ![Knapsack DP scaling](outputs/benchmarks/knapsack.png) |
| **TSP Runtime** | **Pipeline Stage Breakdown** |
| ![TSP runtime](outputs/benchmarks/tsp_runtime.png) | ![Pipeline stage breakdown](outputs/benchmarks/pipeline_stages.png) |

</details>

## How It Works
Given a list of pending parcels (`parcels.csv`) and a city road network (`graph.json`), the planner runs a four-stage pipeline to build a single delivery trip:

1. **Prioritization (Merge Sort):** Parcels are sorted by earliest delivery deadline first, breaking ties by priority (1–5) and parcel ID. Merge Sort is used as the primary sorter because it is stable and guarantees $O(n \log n)$ time even on already-sorted or reverse-sorted lists. Quick Sort is also implemented for runtime comparison.
2. **Box Filling (0/1 Knapsack DP):** Because a delivery van has a fixed weight limit and parcels cannot be split, a bottom-up Dynamic Programming table picks the subset of parcels that maximizes total utility value without exceeding capacity. Weights are scaled into `0.5 kg` units so fractional weights map cleanly to integer columns. Remaining parcels are marked as deferred.
3. **Shortest Paths (Dijkstra's Algorithm):** Using a min-heap priority queue, Dijkstra computes the shortest road distance and junction-by-junction path between the depot and every selected delivery stop.
4. **Route & Loading Plan (Nearest-Neighbor TSP):** Starting from the depot, the router greedily picks the next stop—either by pure shortest distance (`distance` mode) or by balancing distance against upcoming deadlines (`deadline_aware` mode)—and returns to the depot. Selected parcels are then listed in reverse visit order (LIFO) so items for the first stop sit closest to the van door.

## Requirements
- Python 3.10 or newer
- Standard library only for all core algorithms and unit tests
- `matplotlib` for route maps, packing charts, benchmark plots, and terminal screenshot proofs

## Execution Steps
```bash
pip install -r requirements.txt

python -m courier demo                                   # run small, medium, large datasets
python -m courier plan --data data/small --capacity 15 --out outputs/small
python -m courier path D J --data data/small             # query a single shortest path
python -m unittest -v                                    # run unit tests
python benchmarks/benchmark.py                           # generate runtime CSVs & charts
python scripts/capture_outputs.py                        # generate terminal proof screenshots
```

### `plan` Options
| Option | Default | Description |
|---|---|---|
| `--data` | `data/small` | Dataset folder containing `parcels.csv` and `graph.json` |
| `--capacity` | `15` | Vehicle weight capacity in kg |
| `--speed` | `25` | Average courier speed in km/h |
| `--service` | `3` | Service time per stop in minutes |
| `--mode` | `deadline_aware` | `deadline_aware` or `distance` |
| `--out` | `outputs/run` | Output directory for `plan.txt`, `plan.json`, `dp_table.csv`, and PNGs |
| `--all` | off | Print every selected and deferred parcel |
| `--no-charts` | off | Skip generating PNG figures |

## Sample Datasets & Outputs
| Dataset | Nodes | Roads | Parcels | Default Capacity | Generated Outputs |
|---|---|---|---|---|---|
| `small` | 10 | 19 | 12 | 15 kg | `outputs/small/` (full route map with road weights) |
| `medium` | 40 | 86 | 50 | 40 kg | `outputs/medium/` |
| `large` | 200 | 422 | 250 | 100 kg | `outputs/large/` |

Each run writes:
- `plan.txt` & `plan.json` — trip summary, loading order, deferred list, and stage timings
- `dp_table.csv` — full 0/1 Knapsack DP matrix for verification
- `route_map.png` & `packing_plan.png` — visual route and weight/value breakdown

## Project Structure
```text
courier/        models, sorting, knapsack, graph, routing, planner, report, visualize, cli
data/           small (10 nodes), medium (40 nodes), large (200 nodes)
tests/          unittest suite (test_courier.py)
benchmarks/     benchmark.py (sorting, knapsack, pipeline, TSP scaling)
scripts/        generate_data.py, capture_outputs.py
outputs/        plans, DP tables, route maps, benchmark CSVs & charts
docs/           DESIGN.md, REPORT.md, screenshots/
```

## Assignment Phase Mapping
| Phase | Implementation | Evidence |
|---|---|---|
| **Phase 1:** Design & Planning | `courier/models.py` | [docs/DESIGN.md](docs/DESIGN.md) |
| **Phase 2:** Prioritization & Box Filling | `courier/sorting.py`, `courier/knapsack.py` | `outputs/*/dp_table.csv`, `packing_plan.png`, `01_plan_small.png` |
| **Phase 3:** Route Maker & Graph | `courier/graph.py`, `courier/routing.py` | `outputs/*/route_map.png`, `02_path_query.png` |
| **Phase 4:** Performance & Testing | `tests/test_courier.py`, `benchmarks/benchmark.py` | `outputs/benchmarks/`, `04_unit_tests.png` |
| **Phase 5:** Final Report & Demo | `courier/cli.py`, `scripts/capture_outputs.py` | [docs/REPORT.md](docs/REPORT.md), `docs/screenshots/` |

## Terminal Output & Test Proofs

#### 1. Courier Plan (`data/small`, 15 kg capacity)
![Small dataset plan output](docs/screenshots/01_plan_small.png)

#### 2. Dijkstra Shortest-Path Query (`D -> J`)
![Dijkstra shortest path query](docs/screenshots/02_path_query.png)

#### 3. Multi-Dataset Demo (`small`, `medium`, `large`)
![Multi-dataset demo output](docs/screenshots/03_demo_all.png)

#### 4. Unit Test Suite (`unittest -v`)
![Unit tests passing](docs/screenshots/04_unit_tests.png)

---

**Name:** Prabhat Bhatia  
**Roll No:** 2501410006  
**Course:** B.Tech CSE – Cyber Security, Semester III, Section A  
**Subject:** Design & Analysis of Algorithms (`ETCCDA302`)  
