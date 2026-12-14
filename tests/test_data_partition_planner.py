import json

from data_partition_planner import MB, recommend_plan
from data_partition_planner.cli import main


def test_small_dataset_no_partition():
    plan = recommend_plan(
        {"dataset": "tiny", "total_bytes": 10 * MB, "file_count": 2, "has_event_time": True}
    )
    assert plan["strategy"] == "none"
    assert plan["compaction"] is None


def test_small_files_trigger_compaction():
    plan = recommend_plan(
        {"dataset": "many", "total_bytes": 100 * MB, "file_count": 1000, "has_event_time": True}
    )
    assert plan["strategy"] == "date"
    assert plan["compaction"] is not None
    assert plan["estimated_files_at_target"] == 1


def test_hash_without_event_time():
    plan = recommend_plan({"dataset": "big", "total_bytes": 500 * 256 * MB, "file_count": 30})
    assert plan["strategy"] == "hash"


def test_cli(tmp_path, capsys):
    stats = tmp_path / "stats.json"
    stats.write_text(
        json.dumps(
            [{"dataset": "tiny", "total_bytes": 1048576, "file_count": 1, "has_event_time": True}]
        )
    )
    assert main([str(stats), "--format", "json"]) == 0
    assert '"strategy": "none"' in capsys.readouterr().out
