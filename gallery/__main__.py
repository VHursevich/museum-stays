import argparse, csv, sqlite3, json
from pathlib import Path
from .analysis import compute, read
from .strip import plot


def main():
    p = argparse.ArgumentParser(
        description="Reconstruct gallery traffic without expanding individual minutes"
    )
    p.add_argument("input", type=Path)
    p.add_argument("--gap", type=int, default=30)
    p.add_argument("--limit", type=int, default=3)
    p.add_argument("--svg", type=Path)
    args = p.parse_args()
    try:
        with args.input.open(encoding="utf-8-sig", newline="") as stream:
            report = compute(read(stream), args.gap, args.limit)
        if args.svg:
            if args.svg.resolve() == args.input.resolve() or args.svg.suffix != ".svg":
                raise ValueError("choose a separate SVG")
            args.svg.write_text(plot(report))
        print(json.dumps(report, indent=2))
    except (ValueError, sqlite3.Error, csv.Error, OSError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
