"""Apply explicit visual findings from local/ to the audit/QC forms, preserving QC identity.

This does not infer OK or error codes from script flags. Findings must be supplied
after reviewing every numbered camera/Top/Side card. It refuses missing findings.
python src/apply_local_reviews.py --revisit 60
"""
import argparse
import csv
import json
from pathlib import Path

def load_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))


def save_csv(path,fields,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)


def apply(queue,findings,audit,qc):
    if set(findings)!={str(i) for i in range(1,len(queue)+1)}:
        raise ValueError("Every rendered card needs an explicit visual finding")
    for finding in findings.values():
        code,level=finding["code"],finding["level"]
        if code not in {"OK",*[f"E{i}" for i in range(1,9)]} or not finding["note"].strip():
            raise ValueError("Invalid or missing visual finding")
        if (code=="OK" and level) or (code!="OK" and level not in {"nang","chinh","nhe"}):
            raise ValueError("Invalid review level")
    if any(r["opened"]=="Y" for r in audit):
        raise ValueError("Audit already contains openings; do not apply the same findings twice")
    qc_map={(r["lot"],r["frame"],r["box_id"]):r for r in qc}
    for i,row in enumerate(queue,1):
        f=findings[str(i)]
        note=f"AI hỗ trợ xem local camera/Top/Side, kiểm nhanh xấp xỉ, card {i:02d}: {f['note']}"
        if row["phase"]=="T6-QC":
            target=qc_map[row["lot"],row["frame"],row["box_id"]]
            target.update(reviewer="P1",code=f["code"],level=f["level"],note=note)
        else:
            audit.append(dict(lot=row["lot"],frame=row["frame"],box_id=row["box_id"],
                              **{"class":row["class"],"pass":row["phase"][-1]},reviewer="P1",opened="Y",
                              code=f["code"],level=f["level"],scope="local_camera_top_side",
                              fixed="Y" if f.get("fixed") else "N",note=note))
    return audit,qc


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--queue",type=Path,default=Path("local/review_queue.csv"))
    p.add_argument("--findings",type=Path,default=Path("local/review_findings.json"))
    p.add_argument("--revisit",type=int,nargs="*",default=[],help="card numbers actually opened again for T4")
    args=p.parse_args()
    queue=load_csv(args.queue)
    findings=json.loads(args.findings.read_text(encoding="utf-8"))
    audit_path,qc_path=Path("ket-qua/audit_log.csv"),Path("ket-qua/qc.csv")
    audit,qc=apply(queue,findings,load_csv(audit_path),load_csv(qc_path))
    for number in args.revisit:
        if not 1<=number<=len(queue) or queue[number-1]["phase"]=="T6-QC":
            raise ValueError("Only actually revisited T4 cards belong in the opening budget")
        extra=next(r for r in audit if f"card {number:02d}:" in r["note"])
        audit.append(dict(extra,note=f"Mở lại card {number:02d} với camera khác để phân xử. "+findings[str(number)]["note"]+" Tính thêm 1 lượt T4."))
    save_csv(audit_path,list(audit[0]),audit)
    save_csv(qc_path,list(qc[0]),qc)
    print(f"Saved {sum(r['opened']=='Y' for r in audit)} actual local T4 openings and {len(qc)} visual QC findings.")


if __name__=="__main__":main()
