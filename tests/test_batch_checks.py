"""Regression: whole-lot corrections must not turn ordinary model variation into faults."""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location("batch_checks", Path(__file__).parents[1] / "src/batch_checks.py")
bc = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bc)


@pytest.fixture(scope="module")
def synthetic(tmp_path_factory):
    root = tmp_path_factory.mktemp("batch_rules")
    rng = np.random.default_rng(216)
    objects = [("Car", x, -5., 4.4, 1.8, 1.5) for x in (-16., 0., 16.)]
    objects += [("Cyclist", x, 4., 1.9, .7, 1.7) for x in (-16., 0., 16.)]
    cloud = [np.c_[rng.uniform(-30, 30, (6000, 2)), np.full(6000, -1.7)]]
    for cls, x, y, l, w, h in objects:
        n = 500 if cls == "Car" else 250
        cloud.append(np.c_[rng.uniform(x-l/2, x+l/2, n), rng.uniform(y-w/2, y+w/2, n),
                           rng.uniform(-1.65, -1.7+h, n)])
    xyz = np.vstack(cloud)
    points = np.c_[xyz, np.zeros(len(xyz))].astype("<f4")
    for i in range(1, 7):
        folder = root / f"lo{i}"
        (folder / "lidar").mkdir(parents=True)
        frames = {}
        for f in range(4):
            name = f"s01f{f:02d}"
            points.tofile(folder / "lidar" / f"{name}.bin")
            items = []
            for cls, x, y, l, w, h in objects:
                scale = .8 if i == 4 and cls == "Car" else 1.
                nh = h*scale
                items.append(dict(label=cls, x=x + (.5 if i == 1 else 0),
                                  y=y + (-.4 if i == 1 else 0), z=-1.7+nh/2,
                                  length=l*scale, width=w*scale, height=nh, yaw=0.))
            frames[name] = items
        (folder / "prelabel.json").write_text(json.dumps({"frames": frames}), encoding="utf-8")
    return root


def test_shift_scale_and_clean_controls(synthetic):
    report, _, _ = bc.run(bc.find_lots(synthetic))
    types = {row["lot"]: row["type"] for row in report}
    assert types == {"lo1": "L-XY", "lo2": "L-NONE", "lo3": "L-NONE",
                     "lo4": "L-SIZE", "lo5": "L-NONE", "lo6": "L-NONE"}
    for cls in ("Car", "Cyclist"):
        shift = report[0]["evidence"]["statistics"][cls]["shift_search"]
        assert math.hypot(shift["dx"] + .5, shift["dy"] - .4) <= .15
    json.dumps(report, allow_nan=False)


def test_unknown_ground_and_tiny_class_do_not_become_faults(tmp_path):
    folder = tmp_path / "lo1"
    (folder / "lidar").mkdir(parents=True)
    np.array([[0., 0., -1., 0.]], dtype="<f4").tofile(folder / "lidar/s01f00.bin")
    b = dict(label="Pedestrian", x=0., y=0., z=1., length=.7, width=.7, height=1.7, yaw=0.)
    (folder / "prelabel.json").write_text(json.dumps({"frames": {"s01f00": [b]}}), encoding="utf-8")
    report, flags, _ = bc.run(bc.find_lots(tmp_path))
    assert report[0]["type"] == "L-NONE"
    assert any(row[4] == "E6" for row in flags)
    assert report[0]["evidence"]["statistics"]["Pedestrian"]["median_ground_gap"] is None


def test_boundary_50m_preserves_frame_position_ids(tmp_path):
    b = dict(label="Car", x=50., y=0., z=-1., length=4.4, width=1.8, height=1.5, yaw=-.1)
    path = tmp_path / "boxes.json"
    path.write_text(json.dumps({"frames": {"s01f00": [dict(b, x=50.01), b]}}), encoding="utf-8")
    rows = bc.read_lot(path)
    assert len(rows) == 1 and rows[0]["box_id"] == "p2"
    assert 0 <= rows[0]["yaw"] < math.tau
