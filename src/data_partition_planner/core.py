"""Partitioning and file-compaction planning from dataset size stats."""

from __future__ import annotations

import math

MB = 1024 * 1024


def recommend_plan(stats, target_file_mb=256, min_files_for_partition=20):
    total_bytes = int(stats.get("total_bytes", 0) or 0)
    file_count = int(stats.get("file_count", 0) or 0)
    avg_file = total_bytes / file_count if file_count else 0
    target_bytes = target_file_mb * MB
    reasons = []
    strategy = "none"
    if file_count >= min_files_for_partition:
        strategy = "date"
        reasons.append(f"{file_count} files is enough to benefit from date pruning")
    elif total_bytes >= 50 * target_bytes:
        strategy = "hash"
        reasons.append("dataset is large; hash partitioning bounds scan size")
    if stats.get("has_event_time") and strategy == "none" and total_bytes >= 10 * target_bytes:
        strategy = "date"
        reasons.append("event-time column present and dataset is growing")
    if not stats.get("has_event_time") and strategy == "date":
        strategy = "hash"
        reasons.append("no event-time column; falling back to hash partitioning")
    estimated_files = int(math.ceil(total_bytes / target_bytes)) if total_bytes else 0
    compaction = None
    if file_count >= 10 and avg_file < target_bytes / 4 and estimated_files > 0:
        compaction = {
            "files": file_count,
            "avg_file_mb": round(avg_file / MB, 2),
            "target_after": estimated_files,
            "reduction_pct": round(100 * (1 - estimated_files / file_count), 2)
            if file_count
            else 0.0,
        }
        reasons.append("many small files; compaction recommended")
    if not reasons:
        reasons.append("dataset size is within a single healthy file range")
    return {
        "dataset": stats.get("dataset", ""),
        "strategy": strategy,
        "total_bytes": total_bytes,
        "file_count": file_count,
        "avg_file_mb": round(avg_file / MB, 2),
        "estimated_files_at_target": estimated_files,
        "target_file_mb": target_file_mb,
        "compaction": compaction,
        "reasons": reasons,
    }


def plan_all(datasets, **kwargs):
    plans = [recommend_plan(s, **kwargs) for s in datasets or []]
    return {
        "datasets": plans,
        "total_bytes": sum(p["total_bytes"] for p in plans),
        "needs_attention": [
            p["dataset"] for p in plans if p["compaction"] or p["strategy"] != "none"
        ],
    }
