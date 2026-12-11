"""Build the five-page Day25 PDF from measured evidence, without VF/CVAT images.

Requires reportlab. Run from the repository root: python src/make_presentation.py
"""
from collections import Counter
import csv
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ket-qua"
W, H, M = 960, 540, 44
INK = colors.HexColor("#132D42")
MUTED = colors.HexColor("#506575")
TEAL = colors.HexColor("#007C83")
AMBER = colors.HexColor("#8B4F00")
LIGHT = colors.HexColor("#EDF4F7")


def build():
    fonts = Path("C:/Windows/Fonts")
    pdfmetrics.registerFont(TTFont("Body", str(fonts / "segoeui.ttf")))
    pdfmetrics.registerFont(TTFont("Strong", str(fonts / "segoeuib.ttf")))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Strong")
    normal = ParagraphStyle("normal", fontName="Body", fontSize=15, leading=21, textColor=INK)
    before = {r["lot"]: r for r in json.loads((OUT/"batch_report.json").read_text(encoding="utf-8"))}
    after = {r["lot"]: r for r in json.loads((OUT/"batch_report_sau_sua.json").read_text(encoding="utf-8"))}
    diagnosis = json.loads((OUT/"diagnosis.json").read_text(encoding="utf-8"))
    with (OUT/"qc.csv").open(encoding="utf-8-sig", newline="") as f:
        qc = list(csv.DictReader(f))
    with (OUT/"audit_log.csv").open(encoding="utf-8-sig", newline="") as f:
        audit = list(csv.DictReader(f))
    qc_n = Counter(r["lot"] for r in qc)
    opened = Counter(r["lot"] for r in audit if r["opened"] == "Y")
    graded = Counter(r["lot"] for r in qc if r["reviewer"] and r["code"])
    e6 = Counter(r["lot"] for r in qc if r["code"] == "E6")
    target = OUT / "present.pdf"
    c = canvas.Canvas(str(target), pagesize=(W,H), pageCompression=1)
    c.setTitle("DAY25 T005 - Hồ sơ nộp, ground truth riêng để chấm")
    c.setAuthor("Đỗ Huy Kiên - 202603216 - K5-L2")

    def para(text, x, y, width=W-2*M, size=15, color=INK, bold=False):
        style = ParagraphStyle("p", parent=normal, fontName="Strong" if bold else "Body",
                               fontSize=size, leading=size*1.35, textColor=color)
        p = Paragraph(text, style)
        _, height = p.wrap(width, H)
        if y-height < 35:
            raise ValueError(f"Text overflows slide: {text[:60]}")
        p.drawOn(c, x, y-height)
        return y-height

    def header(number, title, subtitle):
        c.setFillColor(colors.white); c.rect(0,0,W,H,fill=1,stroke=0)
        c.setFillColor(TEAL); c.rect(M, H-42, 48, 4, fill=1, stroke=0)
        para(title, M, H-57, size=28, bold=True)
        para(subtitle, M, H-100, size=13, color=MUTED)
        c.setFont("Body",10); c.setFillColor(MUTED)
        c.drawString(M,18,"T005 · P1 · K5-L2 · 202603216 | AI hỗ trợ kiểm local xấp xỉ - GT giữ kín")
        c.drawRightString(W-M,18,f"{number} / 5")

    def grid(headers, rows, widths, y, size=14):
        for ridx, row in enumerate([headers,*rows]):
            cells=[]; height=30
            for text,width in zip(row,widths):
                style=ParagraphStyle("cell", parent=normal, fontName="Strong" if ridx==0 else "Body",
                                     fontSize=size, leading=size*1.25, textColor=colors.white if ridx==0 else INK)
                p=Paragraph(escape(str(text)),style)
                _,ph=p.wrap(width-16,H)
                cells.append((p,ph)); height=max(height,ph+14)
            if y-height<40: raise ValueError("Table overflows slide")
            c.setFillColor(INK if ridx==0 else (LIGHT if ridx%2 else colors.white))
            c.rect(M,y-height,sum(widths),height,fill=1,stroke=0)
            x=M
            for (p,ph),width in zip(cells,widths):
                p.drawOn(c,x+8,y-7-ph); x+=width
            y-=height
        return y

    def m(source,lot,cls="Car"):
        return source[lot]["evidence"]["statistics"][cls]

    header(1,"Ba lỗi hình học được đối chiếu local","36 frame · 1.060 box ≤50 m trước sửa · 31 lượt T4 và 60 QC có AI hỗ trợ quan sát")
    rows=[]
    measures={
        "lo1":f"Car: {m(before,'lo1')['shift_search']['points_before']:,} / {m(after,'lo1')['shift_search']['points_before']:,} điểm",
        "lo2":"Không cờ hệ thống ở hai lần chạy",
        "lo3":"Yaw đối hướng 7/17 = 41,18%",
        "lo4":f"Car E3: {round(m(before,'lo4')['rate_E3']*135)}/135 / {round(m(after,'lo4')['rate_E3']*135)}/135",
        "lo5":"Pedestrian E2: 7/10; không sửa toàn lô",
        "lo6":f"Car gap: {m(before,'lo6')['median_ground_gap']:.3f} / {m(after,'lo6')['median_ground_gap']:.3f} m"}
    fixes={"lo1":"dx=-0,40; dy=+0,35 m", "lo4":"Car ×1/0,85; giữ đáy", "lo6":"Toàn lô dz=-0,50 m"}
    for lot in before:
        rows.append([lot,before[lot]["type"],measures[lot],fixes.get(lot,"Không sửa"),after[lot]["type"]])
    y=grid(["Lô","Cờ gốc","Trước / sau hoặc bằng chứng","Phép thử","Cờ sau"],rows,[50,88,310,270,154],405)
    para("lo1 còn cờ L-Z Cyclist; mẫu QC cho thấy nhãn trên cây/đối tượng nền. Giữ dx/dy, không hạ tiếp z.",M,y-18,size=14,color=AMBER)
    c.showPage()

    header(2,f"Ngân sách: đã mở {sum(opened.values())} / 40 lượt","18 pass2 + 12 pass3 + 1 lần xem lại camera khác. Phương án local theo yêu cầu chủ repo.")
    rows=[]
    for lot in before:
        allocation=7 if lot in {"lo1","lo2","lo3","lo6"} else 6
        rows.append([lot,allocation,"3 / 2",opened[lot],f"{graded[lot]} / {qc_n[lot]}"])
    y=grid(["Lô","Hạn mức","T4 dự kiến pass2 / pass3","T4 mở thực tế","QC chấm / rút"],rows,[75,125,290,170,212],405)
    y=para("Thực dùng 31 lượt, còn 9 dự phòng. Lần mở lại: lo5 s05f19:p23, hai camera xác nhận bụi cây.",M,y-18,size=16,bold=True)
    para("60/60 QC đã chấm, đúng SHA256 file cuối. T1 dùng frame Day24, tốn 0 lượt của 6 lô.",M,y-12,size=14)
    c.showPage()

    header(3,"Script tìm tín hiệu, cần người phân xử","516 cờ box trước sửa, 397 sau sửa. Một box có thể mang nhiều cờ, không phải số lỗi thật.")
    rows=[
        ["base + ground","n≥8; lệch peer >0,25 m và gap >0,20 m","lo6 L-Z; lo1 còn tín hiệu sau dịch"],
        ["size","≥2 chiều cùng lệch >10%; tỷ lệ trong bảng giảm >20 điểm %","lo4 Car: 0/135 trong bảng; E3 48→1"],
        ["xy","2 class có gain>1,25; vector gần nhau ≤0,25 m","lo1 Car/Cyclist cùng hướng dịch"],
        ["yaw","n≥5; ngược>40% và vượt peer ≥20 điểm %","lo3 chỉ vượt 18,3 điểm %, chưa đảo yaw"],
        ["ecodes","Tỷ lệ E2/E3/E6 theo class và peer","Bằng chứng phụ; không tự suy lỗi cả lô"]]
    y=grid(["Luật","Điều kiện chính","Quan sát"],rows,[130,410,332],405,size=13)
    para("Bỏ sót đã thấy: Cyclist lo5 s05f19:p23 có 512 điểm nhưng là bụi cây. Báo nhầm E2 có thể do nền vỉa hè cao. Camera bổ sung E4/E8, chưa quét hết E5.",M,y-15,size=14,color=AMBER)
    c.showPage()

    header(4,"Release theo đối chiếu lỗi model giữa lô","Gợi ý Rework của summary chỉ xét một lô. Quyết định cuối dùng thứ tự cây README.")
    rows=[[lot,diagnosis["lots"][lot]["verdict"],diagnosis["lots"][lot]["root_cause"],f"QC {graded[lot]}/{qc_n[lot]} · E6 {e6[lot]}/{qc_n[lot]}"] for lot in before]
    y=grid(["Lô","Quyết định","Nhận định gốc","Bằng chứng QC"],rows,[80,150,190,452],405,size=14)
    y=para("Điều tôi bỏ sót: box cây vẫn có 512 điểm; nhiều điểm không chứng minh đúng class hay có vật thật.",M,y-16,size=15,bold=True)
    y=para("Nháp Hold chuyển Release sau kiểm local, trước khóa. E6 ở 5 lô: 45,5–62,5%, cùng kiểu cây/cột/rào; ghi lỗi model thay vì suy L-OTHER riêng.",M,y-8,size=14)
    para("Coach: ground truth riêng để chấm, không công bố. Giữ quyết định theo bằng chứng local; tự phản biện bằng số liệu, chưa có đối soát Gold.",M,y-8,size=14,color=AMBER)
    c.showPage()

    header(5,"Tin model khi có đối chứng và kiểm trực quan","T1 đã rà 10 box đầu + Bus bằng ảnh/Side local; T4/QC có AI hỗ trợ, GT Coach giữ kín.")
    for x,value,label in [(M,"81,25%","Công tiết kiệm T1: 4,5 / 24"),
                           (355,"516 / 397","Cờ trước / sau 3 phép thử"),
                           (665,"60 / 60","QC đã chấm / đã rút")]:
        para(value,x,380,width=260,size=40,bold=True,color=TEAL)
        para(label,x,318,width=260,size=15)
    y=para("Day24: E2 nguồn T giảm 5→1; Bus s02f10:m1 bị bỏ sót hoàn toàn trong pre-label. Score cao và ít cờ vẫn không chứng minh không thiếu vật.",M,255,size=18)
    y=para("Day25: lo4 Car E3 48→1, lo6 gap 0,518→0,018 m và ảnh/Side hỗ trợ giữ phép sửa. QC ghi 33 lỗi chính, 9 lỗi nhẹ; lỗi model vẫn được giữ trong hồ sơ.",M,y-16,size=18)
    para("Bài học: so sánh liên lô trước khi sửa đồng loạt; camera phân biệt vật thật với cây. Chưa có Gold nên chưa tính mức cải thiện công sửa chuẩn 6 lô.",M,y-16,size=18,bold=True)
    c.showPage()
    c.save()
    print(f"5 trang, không ảnh dữ liệu -> {target}")


if __name__ == "__main__":
    build()
