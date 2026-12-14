"""CLI for data-partition-planner."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import plan_all


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-partition-planner", description="Recommend partitioning from size stats."
    )
    p.add_argument(
        "stats",
        nargs="?",
        default="-",
        type=Path,
        help="JSON stats file: [{dataset, total_bytes, file_count, has_event_time}]",
    )
    p.add_argument("--target-file-mb", type=int, default=256)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if str(args.stats) == "-" else args.stats.read_text(encoding="utf-8")
        )
        data = json.loads(text)
        datasets = data.get("datasets", data) if isinstance(data, dict) else data
        report = plan_all(datasets, target_file_mb=args.target_file_mb)
        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            for plan in report["datasets"]:
                print(
                    f"{plan['dataset']}: strategy={plan['strategy']} "
                    f"avg_file_mb={plan['avg_file_mb']} "
                    f"est_files={plan['estimated_files_at_target']}"
                )
                for reason in plan["reasons"]:
                    print(f"  - {reason}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
