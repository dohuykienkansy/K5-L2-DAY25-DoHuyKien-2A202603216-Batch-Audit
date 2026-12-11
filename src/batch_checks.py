"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
Six lot rules compare class statistics with the other available lots. Flags are
screening hypotheses; camera checks and T6 reviews remain separate evidence.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0
MIN_N = 8


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}
        self._inside = {}
        self._ground = {}
        self.metrics = {}
        self.peers = []

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        key = tuple(box[k] for k in ("frame", "x", "y", "z", "l", "w", "h", "yaw"))
        if key in self._inside:
            return self._inside[key]
        pts, u, v = self.footprint(box)
        self._inside[key] = pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]
        return self._inside[key]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        key = tuple(box[k] for k in ("frame", "x", "y", "l", "w", "yaw"))
        if key in self._ground:
            return self._ground[key]
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        self._ground[key] = ground
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def median(values):
    return float(statistics.median(values)) if values else None


def peer_value(ctx, cls, key):
    values = [m[cls][key] for m in ctx.peers if cls in m and m[cls]["n"] >= MIN_N
              and m[cls].get(key) is not None]
    return median(values) if len(values) >= 3 else None


def result(kind, evidence, classes):
    return {"flag": bool(classes), "type": kind if classes else "L-NONE",
            "evidence": evidence, "classes": classes}


def z_evidence(ctx):
    evidence, classes = {}, []
    for cls, m in ctx.metrics.items():
        if m["n"] < MIN_N:
            continue
        ref = peer_value(ctx, cls, "median_base")
        gap_ref = peer_value(ctx, cls, "median_ground_gap")
        ref = REF_BASE[cls] if ref is None else ref
        gap_ref = 0.0 if gap_ref is None else gap_ref
        delta, gap = m["median_base"] - ref, m["median_ground_gap"]
        evidence[cls] = {"n": m["n"], "base": m["median_base"], "peer_base": ref,
                         "base_delta": delta, "n_ground": m["n_ground"], "ground_gap": gap,
                         "peer_ground_gap": gap_ref}
        # Both tests are necessary: absolute VF bases alone flag ordinary Cyclists.
        if (m["n_ground"] >= MIN_N and gap is not None and abs(delta) > 0.25
                and abs(gap - gap_ref) > 0.20 and delta * (gap - gap_ref) > 0):
            classes.append(cls)
    return evidence, classes


def batch_rule_base(lot, ctx):
    evidence, classes = z_evidence(ctx)
    return result("L-Z", evidence, classes)


def batch_rule_ground(lot, ctx):
    evidence, classes = z_evidence(ctx)
    return result("L-Z", evidence, classes)


def batch_rule_size(lot, ctx):
    evidence, classes = {}, []
    for cls, m in ctx.metrics.items():
        if m["n"] < MIN_N:
            continue
        refs = [peer_value(ctx, cls, f"median_{k}") for k in "lwh"]
        if any(v is None for v in refs):
            refs = [4.42, 1.80, 1.55] if cls == "Car" else []
        ratios = [m[f"median_{k}"] / ref for k, ref in zip("lwh", refs)]
        peer_inside = peer_value(ctx, cls, "inside_4_3")
        evidence[cls] = {"n": m["n"], "ratios_lwh": ratios,
                         "inside_4_3": m["inside_4_3"], "peer_inside_4_3": peer_inside}
        # A scattered outlier or one naturally small dimension is not a lot fault.
        coherent = sum(r < 0.90 for r in ratios) >= 2 or sum(r > 1.10 for r in ratios) >= 2
        if coherent and (peer_inside is None or m["inside_4_3"] < peer_inside - 0.20):
            classes.append(cls)
    return result("L-SIZE", evidence, classes)


def shift_search(boxes, ctx):
    """Point support in a bounded translation grid. Return only numbers, never VF images.

    Maximise sum of log point counts so a single nearby vehicle cannot dominate.
    This proposes an alignment; it does not determine object identity or yaw sign.
    """
    cropped = []
    for b in boxes:
        pts = ctx.points(b["frame"])
        radius = math.hypot(b["l"], b["w"]) / 2 + 1.3
        keep = ((abs(pts[:, 0] - b["x"]) <= radius)
                & (abs(pts[:, 1] - b["y"]) <= radius)
                & (abs(pts[:, 2] - b["z"]) <= b["h"] / 2))
        cropped.append((b, pts[keep, :2], math.cos(b["yaw"]), math.sin(b["yaw"])))

    def measure(dx, dy):
        counts = []
        for b, xy, c, s in cropped:
            x, y = xy[:, 0] - b["x"] - dx, xy[:, 1] - b["y"] - dy
            counts.append(int(np.count_nonzero((abs(c*x+s*y) <= b["l"]/2)
                                               & (abs(-s*x+c*y) <= b["w"]/2))))
        return float(np.log1p(counts).sum()), sum(counts), sum(n < 5 for n in counts)

    original = measure(0, 0)
    best, bx, by = original, 0.0, 0.0
    for dx in np.linspace(-0.8, 0.8, 9):
        for dy in np.linspace(-0.8, 0.8, 9):
            candidate = measure(float(dx), float(dy))
            if candidate[0] > best[0] + 1e-9:
                best, bx, by = candidate, float(dx), float(dy)
    cx, cy = bx, by
    for dx in np.linspace(cx-0.15, cx+0.15, 7):
        for dy in np.linspace(cy-0.15, cy+0.15, 7):
            candidate = measure(float(dx), float(dy))
            if candidate[0] > best[0] + 1e-9:
                best, bx, by = candidate, float(dx), float(dy)
    return {"n": len(boxes), "dx": round(bx, 3), "dy": round(by, 3),
            "points_before": original[1], "points_best": best[1],
            "point_gain": best[1] / max(original[1], 1),
            "log_gain_per_box": (best[0] - original[0]) / max(len(boxes), 1),
            "E6_before": original[2], "E6_best": best[2]}


def batch_rule_xy(lot, ctx):
    evidence = {cls: m["shift_search"] for cls, m in ctx.metrics.items() if "shift_search" in m}
    strong = [(cls, m) for cls, m in evidence.items()
              if math.hypot(m["dx"], m["dy"]) > 0.30 and m["point_gain"] > 1.25
              and m["log_gain_per_box"] > 0.15]
    classes = set()
    for cls, m in strong:
        for other, n in strong:
            if cls != other and math.hypot(m["dx"]-n["dx"], m["dy"]-n["dy"]) <= 0.25:
                classes.update((cls, other))
    return result("L-XY", evidence, sorted(classes))


def batch_rule_yaw(lot, ctx):
    m = ctx.metrics.get("Cyclist", {})
    peers = [p["Cyclist"]["yaw_opposite_rate"] for p in ctx.peers
             if p.get("Cyclist", {}).get("yaw_pairs", 0) >= 5]
    ref = median(peers) if len(peers) >= 3 else None
    ratio = m.get("yaw_opposite_rate")
    flagged = (m.get("yaw_pairs", 0) >= 5 and ratio is not None and ratio > 0.40
               and ref is not None and ratio - ref >= 0.20)
    return result("L-YAW", {"n_pairs": m.get("yaw_pairs", 0), "opposite_rate": ratio,
                           "peer_rate": ref, "requires_camera_confirmation": True},
                  ["Cyclist"] if flagged else [])


def batch_rule_ecodes(lot, ctx):
    evidence = {}
    for cls, m in ctx.metrics.items():
        evidence[cls] = {code: {"rate": m[f"rate_{code}"],
                               "peer_rate": peer_value(ctx, cls, f"rate_{code}")}
                         for code in ("E2", "E3", "E6")}
    # Correlated flags are diagnostic evidence, not independent lot diagnoses.
    return result("L-OTHER", evidence, [])


def collect_metrics(boxes, ctx):
    metrics = {}
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        gaps, dxs, dys, points = [], [], [], []
        codes = {c: 0 for c in ("E2", "E3", "E6")}
        for b in group:
            ground = ctx.ground_z(b)
            if ground is not None:
                gaps.append(base(b) - ground)
            pts = ctx.points_in(b)
            points.append(len(pts))
            if len(pts) >= 15:
                dxs.append(float(pts[:, 0].mean()) - b["x"])
                dys.append(float(pts[:, 1].mean()) - b["y"])
            for rule in (rule_base, rule_size, rule_points):
                for code in rule(b, ctx):
                    codes[code] += 1
        m = {"n": len(group), **{f"median_{k}": median([b[k] for b in group]) for k in "lwh"},
             "median_base": median([base(b) for b in group]), "n_ground": len(gaps),
             "median_ground_gap": median(gaps), "median_points": median(points),
             "n_centroids": len(dxs), "median_dx": median(dxs), "median_dy": median(dys),
             "inside_4_3": sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", SIZES[cls]))
                                for b in group) / len(group),
             **{f"rate_{code}": count/len(group) for code, count in codes.items()}}
        if cls in {"Car", "Cyclist"} and len(group) >= MIN_N:
            m["shift_search"] = shift_search(group, ctx)
        if cls == "Cyclist":
            angles = []
            for b in group:
                cars = [c for c in ctx.neighbors(b, 8.0) if c["label"] == "Car"]
                if cars:
                    car = min(cars, key=lambda c: math.hypot(c["x"]-b["x"], c["y"]-b["y"]))
                    angles.append(abs((b["yaw"]-car["yaw"]+math.pi) % math.tau-math.pi))
            m.update(yaw_pairs=len(angles), yaw_opposite_rate=sum(a > 3*math.pi/4 for a in angles)/len(angles)
                     if angles else None)
        metrics[cls] = m
    return metrics


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    prepared = {}
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        ctx.metrics = collect_metrics(boxes, ctx)
        prepared[name] = (boxes, ctx)
    for name, (boxes, ctx) in prepared.items():
        ctx.peers = [c.metrics for n, (_, c) in prepared.items() if n != name]
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        checks = {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            checks[rule_name] = result
        active = [r for r in checks.values() if r["flag"]]
        priority = {"L-XY": 0, "L-SIZE": 1, "L-Z": 2, "L-YAW": 3, "L-OTHER": 4}
        active.sort(key=lambda r: priority[r["type"]])
        evidence = {"statistics": ctx.metrics, "rules": checks,
                    **{f"median_base_{cls.lower()}": m["median_base"] for cls, m in ctx.metrics.items()}}
        report.append({"lot": name, "flag": bool(active), "type": active[0]["type"] if active else "L-NONE",
                       "evidence": evidence, "candidate_types": sorted({r["type"] for r in active}),
                       "requires_visual_review": True})
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
