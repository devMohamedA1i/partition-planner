# data-partition-planner

Recommends optimal date/hash partitioning and file-compaction plans from dataset size statistics. Written in Python for data pipelines, data quality, and analytics, it runs locally and its test suite is fully testable offline.

## Problem

Partitioning too early hurts, too late hurts more. This planner takes per-dataset size stats and recommends none/date/hash strategies at a target file size, flagging small-file compaction opportunities.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Plan from a stats JSON file:

```bash
data-partition-planner stats.json
```

3. Or as JSON with a custom target:

```bash
data-partition-planner stats.json --target-file-mb 128 --format json
```

## Architecture

Date partitioning needs many files plus an event-time column (hash fallback otherwise); very large datasets hash-partition to bound scan size. Compaction is flagged when average files are far below target with many more files than needed.

## Usage

```python
from data_partition_planner import recommend_plan

plan = recommend_plan(
    {"dataset": "events", "total_bytes": 10**10, "file_count": 9000, "has_event_time": True}
)
print(plan["strategy"])
```

CLI flags: positional `stats` (or `-`), `--target-file-mb`, and `--format {text,json}`.

## License

Apache-2.0. See [LICENSE](LICENSE).
