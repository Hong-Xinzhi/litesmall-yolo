from pathlib import Path

import pytest

from src.data.visdrone import ConversionStats, parse_annotation, sequence_id


def test_sequence_id_uses_detection_suffix():
    assert sequence_id(Path("0000001_02999_d_0000005.jpg")) == "0000001_02999"
    with pytest.raises(ValueError):
        sequence_id(Path("bad_name.jpg"))


def test_parse_annotation_filters_ignored_and_clips_bbox():
    text = "\n".join(
        [
            "0,0,20,20,1,0,0,0",
            "2,2,10,10,1,1,0,0",
            "90,90,20,20,1,4,0,0",
            "10,10,0,0,1,2,0,0",
            "10,10,5,5,1,11,0,0",
            "30,30,10,10,1,2,0,0",
        ]
    )
    boxes, stats = parse_annotation(text, 100, 100)
    assert isinstance(stats, ConversionStats)
    assert stats.kept == 2
    assert stats.skipped_ignored_category == 2
    assert stats.skipped_ignored_region == 1
    assert stats.skipped_invalid == 1
    assert boxes[0].class_id == 3
    assert boxes[0].cx == pytest.approx(0.95)
    assert boxes[0].cy == pytest.approx(0.95)
    assert boxes[0].w == pytest.approx(0.10)
    assert boxes[0].h == pytest.approx(0.10)
    assert boxes[1].class_id == 1