<h1 align=center>Mini Courier Planner</h1>
<p align="center">An integrated Python courier-planning prototype that prioritizes parcels, solves 0/1 Knapsack box filling via Dynamic Programming, computes shortest paths with Dijkstra's Algorithm, and generates a delivery route using Nearest-Neighbor TSP approximation.</p>

---

![Route map for the small dataset](outputs/small/route_map.png)

## Requirements
- Python 3.10 or newer
- Standard library for all core algorithms and unit tests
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

**Name:** Prabhat Bhatia  
**Roll No:** 2501410006  
**Course:** B.Tech CSE – Cyber Security, Semester III, Section A  
**Subject:** Design & Analysis of Algorithms (`ETCCDA302`)  