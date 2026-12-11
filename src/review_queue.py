"""Prepare numeric lookup sheets locally. Never mark a suggested box as reviewed.

python src/review_queue.py --data data --fixed ket-qua --out local/review_queue.csv
After a geometry change, redraw QC before regenerating this lookup sheet.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import random

import batch_checks as bc


FIELDS = ("phase", "lot", "frame", "box_id", "class", "pp_id", "range_m",
          "x", "y", "z", "l", "w", "h", "yaw_deg", "points", "base",
          "ground_gap", "suggested_codes", "source", "status")


def make_queue(data, fixed):
    rng = random.Random("T005")
    report = {row["lot"]: row for row in json.loads((fixed / "batch_report.json").read_text(encoding="utf-8"))}
    rows = []
    for lot, (folder, raw_path) in bc.find_lots(data).items():
        boxes = bc.read_lot(raw_path)
        kind = report[lot]["type"]
        cls = "Car" if kind in {"L-SIZE", "L-Z"} else ("Cyclist" if kind == "L-YAW" else None)
        pool = [b for b in boxes if not cls or b["label"] == cls]
        ctx = bc.LotContext(folder, boxes)
        clear = [b for b in pool if 3 <= math.hypot(b["x"], b["y"]) < 30
                 and len(ctx.points_in(b)) >= 15]
        if len(clear) >= 5:
            pool = clear
        # Two near objects and one seeded random object, then two different final objects.
        ordered = sorted(pool, key=lambda b: (math.hypot(b["x"], b["y"]), b["frame"], b["box_id"]))
        if kind == "L-XY":
            near = [next(b for b in ordered if b["label"] == c) for c in ("Car", "Cyclist")
                    if any(b["label"] == c for b in ordered)]
        else:
            near = ordered[:2]
        remaining = [b for b in pool if b not in near]
        selected = near + rng.sample(remaining, min(1, len(remaining)))
        references = {(b["frame"], b["box_id"]) for b in selected}
        sources = [("T4-pass2", raw_path, selected, ctx)]
        final_path = fixed / f"{lot}_fixed.json"
        if not final_path.is_file():
            final_path = raw_path
        final = bc.read_lot(final_path)
        ctx_final = bc.LotContext(folder, final)
        remaining = [b for b in final if (b["frame"], b["box_id"]) not in references
                     and (not cls or b["label"] == cls)]
        clear = [b for b in remaining if 3 <= math.hypot(b["x"], b["y"]) < 30
                 and len(ctx_final.points_in(b)) >= 15]
        if len(clear) >= 2:
            remaining = clear
        if kind == "L-XY":
            verification = [rng.choice([b for b in remaining if b["label"] == c])
                            for c in ("Car", "Cyclist") if any(b["label"] == c for b in remaining)]
        else:
            verification = rng.sample(remaining, min(2, len(remaining)))
        sources.append(("T4-pass3", final_path, verification, ctx_final))
        with (fixed / "qc.csv").open(encoding="utf-8-sig", newline="") as handle:
            qc = [r for r in csv.DictReader(handle) if r["lot"] == lot]
        mapping = {(b["frame"], b["box_id"]): b for b in final}
        sources.append(("T6-QC", final_path, [mapping[r["frame"], r["box_id"]] for r in qc], ctx_final))
        for phase, path, selected, context in sources:
            raw = json.loads(path.read_text(encoding="utf-8"))["frames"]
            for b in selected:
                ground = context.ground_z(b)
                row = dict(phase=phase, lot=lot, frame=b["frame"], box_id=b["box_id"],
                           **{"class": b["label"]}, pp_id=raw[b["frame"]][int(b["box_id"][1:])-1].get("pp_id", ""),
                           range_m=round(math.hypot(b["x"], b["y"]), 2),
                           **{k: b[k] for k in ("x", "y", "z", "l", "w", "h")},
                           yaw_deg=round(math.degrees(b["yaw"]), 2), points=len(context.points_in(b)),
                           base=round(bc.base(b), 4),
                           ground_gap="" if ground is None else round(bc.base(b)-ground, 4),
                           suggested_codes=";".join(c for rule in (bc.rule_base, bc.rule_size, bc.rule_points)
                                                    for c in rule(b, context)),
                           source=path.as_posix(), status="CHUA_MO_CVAT")
                rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--fixed", type=Path, default=Path("ket-qua"))
    parser.add_argument("--out", type=Path, default=Path("local/review_queue.csv"))
    args = parser.parse_args()
    if "local" not in args.out.parts:
        parser.error("Lưu bảng tra cứu vào local/ theo RULES.md")
    rows = make_queue(args.data, args.fixed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} đề xuất/tra cứu, 0 lượt được tự nhận là đã kiểm -> {args.out}")


if __name__ == "__main__":
    main()
