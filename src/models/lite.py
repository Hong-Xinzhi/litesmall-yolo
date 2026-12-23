import torch
from torch import nn
from ultralytics.nn.modules import C2f, Conv


class DSConv(nn.Module):
    """Depthwise 3x3 convolution followed by pointwise projection."""

    def __init__(self, c1: int, c2: int, k: int = 3, s: int = 1, g: int = 1, act: bool = True):
        super().__init__()
        self.dw = Conv(c1, c1, k, s, g=c1, act=act)
        self.pw = Conv(c1, c2, 1, 1, g=g, act=act)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.pw(self.dw(x))


class LiteBottleneck(nn.Module):
    """Drop-in replacement for both 3x3 convolutions in YOLOv8 Bottleneck."""

    def __init__(self, c1: int, c2: int, shortcut: bool = True, g: int = 1, k=(3, 3), e: float = 0.5):
        super().__init__()
        hidden = int(c2 * e)
        self.cv1 = DSConv(c1, hidden, k[0], 1, g=1)
        self.cv2 = DSConv(hidden, c2, k[1], 1, g=g)
        self.add = shortcut and c1 == c2

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        y = self.cv2(self.cv1(x))
        return x + y if self.add else y


def _replace_bottleneck(block: nn.Module) -> LiteBottleneck:
    if not hasattr(block, "cv1") or not hasattr(block, "cv2") or not hasattr(block, "add"):
        raise TypeError(f"Unsupported Bottleneck type: {type(block).__name__}")
    return LiteBottleneck(
        c1=block.cv1.conv.in_channels,
        c2=block.cv2.conv.out_channels,
        shortcut=block.add,
        g=block.cv2.conv.groups,
        k=(3, 3),
        e=1.0,
    )


def convert_c2f_to_lite(model: nn.Module, layer_indices: list[int] | None = None) -> list[int]:
    layers = model.model
    targets = range(len(layers)) if layer_indices is None else layer_indices
    converted = []
    for index in targets:
        layer = layers[index]
        if not isinstance(layer, C2f):
            raise TypeError(f"Layer {index} is {type(layer).__name__}, expected C2f")
        layer.m = nn.ModuleList(_replace_bottleneck(block) for block in layer.m)
        converted.append(index)
    return converted