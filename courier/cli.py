import argparse
from pathlib import Path

from .graph import RoadGraph
from .planner import run_planning_pipeline
from .report import format_plan_text, save_plan_outputs
from .visualize import plot_packing_plan, plot_route_map


def cmd_plan(args: argparse.Namespace) -> None:
    data_dir = Path(args.data)
    out_dir = Path(args.out)
    plan, graph = run_planning_pipeline(
        data_dir=data_dir,
        capacity_kg=args.capacity,
        speed_kmh=args.speed,
        service_min=args.service,
        mode=args.mode,
        out_dir=out_dir,
    )
    save_plan_outputs(plan, out_dir, show_all=args.all)
    if not args.no_charts:
        plot_route_map(graph, plan, out_dir / "route_map.png")
        plot_packing_plan(plan, out_dir / "packing_plan.png")
    print(format_plan_text(plan, show_all=args.all))


def cmd_path(args: argparse.Namespace) -> None:
    graph = RoadGraph.from_json(Path(args.data) / "graph.json")
    dist, prev = graph.dijkstra(args.source)
    path = graph.reconstruct_path(prev, args.source, args.target)
    if not path:
        print(f"No path found from {args.source} to {args.target}.")
        return
    print(f"Shortest path {args.source} -> {args.target}: {' -> '.join(path)}")
    print(f"Total distance: {dist[args.target]:.2f} km")


def cmd_demo(_args: argparse.Namespace) -> None:
    configs = [
        ("data/small", 15.0, "outputs/small"),
        ("data/medium", 40.0, "outputs/medium"),
        ("data/large", 100.0, "outputs/large"),
    ]
    for data_dir, cap, out_dir in configs:
        plan, graph = run_planning_pipeline(
            data_dir=Path(data_dir),
            capacity_kg=cap,
            mode="deadline_aware",
            out_dir=Path(out_dir),
        )
        save_plan_outputs(plan, Path(out_dir))
        plot_route_map(graph, plan, Path(out_dir) / "route_map.png")
        plot_packing_plan(plan, Path(out_dir) / "packing_plan.png")
        print(
            f"[{plan.dataset_name}] {len(plan.selected_parcels)} parcels, "
            f"{plan.total_weight_kg:.1f}/{cap:.1f} kg, "
            f"{len(plan.route_stops)} stops, {plan.total_distance_km:.2f} km -> {out_dir}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="courier",
        description="Intelligent Mini-Courier Planner (DAA Capstone)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Run full courier planning pipeline")
    p_plan.add_argument("--data", default="data/small", help="Dataset directory")
    p_plan.add_argument("--capacity", type=float, default=15.0, help="Capacity in kg")
    p_plan.add_argument("--speed", type=float, default=25.0, help="Speed in km/h")
    p_plan.add_argument("--service", type=float, default=3.0, help="Minutes per stop")
    p_plan.add_argument(
        "--mode",
        default="deadline_aware",
        choices=["deadline_aware", "distance"],
        help="Routing strategy",
    )
    p_plan.add_argument("--out", default="outputs/run", help="Output directory")
    p_plan.add_argument("--all", action="store_true", help="Print all parcels")
    p_plan.add_argument("--no-charts", action="store_true", help="Skip PNG generation")
    p_plan.set_defaults(func=cmd_plan)

    p_path = sub.add_parser("path", help="Query shortest path between two nodes")
    p_path.add_argument("source", help="Source node ID")
    p_path.add_argument("target", help="Target node ID")
    p_path.add_argument("--data", default="data/small", help="Dataset directory")
    p_path.set_defaults(func=cmd_path)

    p_demo = sub.add_parser("demo", help="Run small, medium, and large demos")
    p_demo.set_defaults(func=cmd_demo)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
