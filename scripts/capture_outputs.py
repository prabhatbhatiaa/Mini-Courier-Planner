import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"


def render_terminal_image(title: str, command: str, output: str, out_path: Path) -> None:
    """Render command + stdout as a clean dark-terminal PNG for report evidence."""
    lines = [f"$ {command}", ""] + output.strip().splitlines()
    # Cap height if huge
    if len(lines) > 42:
        lines = lines[:40] + ["... (truncated for display)"]

    fig_h = max(3.2, 0.24 * len(lines) + 1.0)
    fig, ax = plt.subplots(figsize=(10.5, fig_h), dpi=130)
    fig.patch.set_facecolor("#1E1E1E")
    ax.set_facecolor("#1E1E1E")
    ax.axis("off")

    text_block = "\n".join(lines)
    ax.text(
        0.02,
        0.96,
        title,
        transform=ax.transAxes,
        color="#4FC3F7",
        fontsize=11,
        fontfamily="monospace",
        fontweight="bold",
        va="top",
    )
    ax.text(
        0.02,
        0.88,
        text_block,
        transform=ax.transAxes,
        color="#E0E0E0",
        fontsize=9.2,
        fontfamily="monospace",
        va="top",
    )
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, facecolor="#1E1E1E", bbox_inches="tight", dpi=130)
    plt.close(fig)


def run_cmd(args: list[str]) -> str:
    proc = subprocess.run(
        [sys.executable] + args,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return (proc.stdout or "") + (proc.stderr or "")


def main() -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)

    # 1. Small dataset full plan
    out_plan = run_cmd(["-m", "courier", "plan", "--data", "data/small", "--capacity", "15", "--out", "outputs/small"])
    render_terminal_image(
        "01 - Courier Plan Output (Small Dataset)",
        "python -m courier plan --data data/small --capacity 15 --out outputs/small",
        out_plan,
        SHOTS / "01_plan_small.png",
    )

    # 2. Shortest path query
    out_path = run_cmd(["-m", "courier", "path", "D", "J", "--data", "data/small"])
    render_terminal_image(
        "02 - Dijkstra Shortest Path Query (D -> J)",
        "python -m courier path D J --data data/small",
        out_path,
        SHOTS / "02_path_query.png",
    )

    # 3. Demo across all datasets
    out_demo = run_cmd(["-m", "courier", "demo"])
    render_terminal_image(
        "03 - Multi-Dataset Demo (Small, Medium, Large)",
        "python -m courier demo",
        out_demo,
        SHOTS / "03_demo_all.png",
    )

    # 4. Unit tests
    out_tests = run_cmd(["-m", "unittest", "-v"])
    render_terminal_image(
        "04 - Unit Test Suite Verification",
        "python -m unittest -v",
        out_tests,
        SHOTS / "04_unit_tests.png",
    )

    print(f"Saved screenshot proofs to {SHOTS}")


if __name__ == "__main__":
    main()
