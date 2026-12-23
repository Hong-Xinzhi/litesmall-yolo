import pytest
import torch
from ultralytics.nn.modules import C2f

from src.models.build import build_model, select_final_variant
from src.models.lite import LiteBottleneck


def _lite_layer_ids(model):
    return [
        index
        for index, layer in enumerate(model.model)
        if isinstance(layer, C2f) and any(isinstance(block, LiteBottleneck) for block in layer.m)
    ]


def test_model_variants_convert_expected_c2f_layers():
    assert _lite_layer_ids(build_model("E0")) == []
    assert _lite_layer_ids(build_model("E1")) == [2, 4, 6, 8, 12, 15, 18, 21]
    assert _lite_layer_ids(build_model("E2")) == [18, 21]
    assert _lite_layer_ids(build_model("E3")) == [2, 4, 6, 8, 12, 15, 18, 21, 24, 27]
    assert _lite_layer_ids(build_model("E3", p2_channels=16)) == [2, 4, 6, 8, 12, 15, 18, 21, 24, 27]
    assert build_model("E3", p2_channels=16).model[18].cv2.conv.out_channels == 16


def test_e1_has_fewer_parameters_and_forward_succeeds():
    e0 = build_model("E0").eval()
    e1 = build_model("E1").eval()
    p0 = sum(p.numel() for p in e0.parameters())
    p1 = sum(p.numel() for p in e1.parameters())
    assert p1 < p0
    with torch.no_grad():
        output = e1(torch.zeros(1, 3, 320, 320))
    assert output is not None


def test_final_variant_prefers_lightweight_candidate():
    rows = {
        "E0": {"params": 3_000_000, "gflops": 8.7},
        "E1": {"params": 2_000_000, "gflops": 5.5},
        "E3_32": {"params": 2_200_000, "gflops": 9.0},
        "E3_16": {"params": 2_100_000, "gflops": 7.5},
    }
    assert select_final_variant(rows) == "E3_16"
    assert select_final_variant({**rows, "E3_16": {"params": 2_100_000, "gflops": 8.8}}) == "E1"
    with pytest.raises(ValueError):
        select_final_variant({**rows, "E3_16": {"params": 2_100_000, "gflops": 0.0}})