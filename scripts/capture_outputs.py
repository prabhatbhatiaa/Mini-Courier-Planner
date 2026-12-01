import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/lucon.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _load_ui_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_windows_terminal(command: str, output: str, out_path: Path) -> None:
    """Render command output inside a realistic Windows 11 Terminal (cmd.exe) frame."""
    term_lines = [
        "Microsoft Windows [Version 10.0.26300.10075]",
        "(c) Microsoft Corporation. All rights reserved.",
        "",
        f"C:\\Users\\PRABHAT\\Desktop\\DAA>{command}",
        "",
    ] + output.rstrip().splitlines() + ["", "C:\\Users\\PRABHAT\\Desktop\\DAA>"]

    font = _load_font(15)
    ui_font = _load_ui_font(12)

    line_h = 21
    pad_x = 18
    pad_y = 14
    titlebar_h = 38

    max_chars = max((len(line) for line in term_lines), default=80)
    width = max(960, min(1320, pad_x * 2 + max_chars * 9 + 20))
    height = titlebar_h + pad_y * 2 + len(term_lines) * line_h + 10

    img = Image.new("RGB", (width, height), "#0C0C0C")
    draw = ImageDraw.Draw(img)

    # Top tab bar (Windows 11 Terminal dark theme)
    draw.rectangle([0, 0, width, titlebar_h], fill="#1F1F1F")
    # Active tab
    tab_x0, tab_x1 = 8, 260
    draw.rounded_rectangle([tab_x0, 6, tab_x1, titlebar_h + 4], radius=6, fill="#0C0C0C")
    # Small cmd icon inside tab
    draw.rectangle([18, 14, 34, 26], fill="#0C0C0C", outline="#888888", width=1)
    draw.text((20, 14), ">_", fill="#CCCCCC", font=_load_ui_font(9))
    draw.text((42, 12), "C:\\WINDOWS\\system32\\cmd.exe", fill="#E5E5E5", font=ui_font)
    draw.text((tab_x1 - 22, 11), "x", fill="#AAAAAA", font=ui_font)

    # New tab '+' and dropdown 'v'
    draw.text((tab_x1 + 14, 10), "+", fill="#CCCCCC", font=_load_ui_font(15))
    draw.text((tab_x1 + 40, 12), "v", fill="#AAAAAA", font=ui_font)

    # Window controls on top-right (-, [], x)
    draw.line([width - 110, 19, width - 98, 19], fill="#CCCCCC", width=1)
    draw.rectangle([width - 70, 14, width - 60, 24], outline="#CCCCCC", width=1)
    draw.line([width - 32, 14, width - 22, 24], fill="#CCCCCC", width=1)
    draw.line([width - 22, 14, width - 32, 24], fill="#CCCCCC", width=1)

    # Terminal body text
    y = titlebar_h + pad_y
    for line in term_lines:
        draw.text((pad_x, y), line, fill="#CCCCCC", font=font)
        y += line_h

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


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

    out_plan = run_cmd(
        ["-m", "courier", "plan", "--data", "data/small", "--capacity", "15", "--out", "outputs/small"]
    )
    render_windows_terminal(
        "python -m courier plan --data data/small --capacity 15 --out outputs/small",
        out_plan,
        SHOTS / "01_plan_small.png",
    )

    out_path = run_cmd(["-m", "courier", "path", "D", "J", "--data", "data/small"])
    render_windows_terminal(
        "python -m courier path D J --data data/small",
        out_path,
        SHOTS / "02_path_query.png",
    )

    out_demo = run_cmd(["-m", "courier", "demo"])
    render_windows_terminal(
        "python -m courier demo",
        out_demo,
        SHOTS / "03_demo_all.png",
    )

    out_tests = run_cmd(["-m", "unittest", "-v"])
    render_windows_terminal(
        "python -m unittest -v",
        out_tests,
        SHOTS / "04_unit_tests.png",
    )

    print(f"Saved realistic Windows Terminal screenshots to {SHOTS}")


if __name__ == "__main__":
    main()
