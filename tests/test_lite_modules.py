import torch
from torch import nn
from ultralytics.nn.modules import C2f

from src.models.lite import LiteBottleneck, convert_c2f_to_lite


class ToyModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = nn.ModuleList([C2f(16, 32, n=2, shortcut=False), C2f(32, 32, n=2, shortcut=True)])


def _param_count(module):
    return sum(p.numel() for p in module.parameters())


def test_convert_c2f_reduces_parameters_and_preserves_shape():
    model = ToyModel().eval()
    x = torch.randn(1, 16, 16, 16)
    expected = model.model[0](x)
    before = _param_count(model.model[0])
    converted = convert_c2f_to_lite(model, [0])
    assert converted == [0]
    assert all(isinstance(block, LiteBottleneck) for block in model.model[0].m)
    assert model.model[0](x).shape == expected.shape
    assert _param_count(model.model[0]) < before
    assert all(not isinstance(block, LiteBottleneck) for block in model.model[1].m)