import json
import sys
from pathlib import Path

import pytest

from src.run_experiments import build_variant_commands, resolve_selection


def test_resolve_selection_maps_candidate_to_final_variant(tmp_path: Path):
    selection = tmp_path / "selection.json"
    selection.write_text(json.dumps({"selected": "E3_16"}), encoding="utf-8")
    assert resolve_selection(selection) == ("E3_16", 16, "E3")
    selection.write_text(json.dumps({"selected": "E1"}), encoding="utf-8")
    assert resolve_selection(selection) == ("E1", 16, "E1")
    selection.write_text(json.dumps({"selected": "NONE"}), encoding="utf-8")
    with pytest.raises(SystemExit):
        resolve_selection(selection)


def test_build_variant_commands_uses_module_entrypoints_and_p2_channels(tmp_path: Path):
    commands = build_variant_commands(
        variant="E3",
        data=Path("data.yaml"),
        weights=Path("weights.pt"),
        root=tmp_path,
        epochs=50,
        batch=8,
        imgsz=640,
        workers=2,
        p2_channels=16,
        device="0",
        warmup=20,
        iterations=100,
    )
    assert list(commands) == ["train", "evaluate", "benchmark"]
    assert commands["train"][:3] == [sys.executable, "-m", "src.train"]
    assert commands["evaluate"][:3] == [sys.executable, "-m", "src.evaluate"]
    assert commands["benchmark"][:3] == [sys.executable, "-m", "src.benchmark"]
    p2_index = commands["train"].index("--p2-channels")
    assert commands["train"][p2_index + 1] == "16"
    eval_weights = commands["evaluate"][commands["evaluate"].index("--weights") + 1]
    assert Path(eval_weights) == tmp_path / "E3" / "train" / "weights" / "best.pt"
    bench_output = commands["benchmark"][commands["benchmark"].index("--output") + 1]
    assert Path(bench_output) == tmp_path / "E3" / "eval" / "benchmark.json"