"""Render local camera/Top/Side review sheets from the exact T4/QC label snapshots.

No browser upload. Generated VF imagery must remain under local/ and out of Git.
python src/local_review.py --queue local/review_queue.csv --out local/review_sheets
"""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import batch_checks as bc

FONT = "C:/Windows/Fonts/segoeui.ttf"
COLORS = {"current": "#00ffb7", "corrected": "#ffcc3b"}
EDGES = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]


def corners(b):
    local = np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
                      [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]], dtype=float)
    local *= np.array([b["l"],b["w"],b["h"]])/2
    c,s=math.cos(b["yaw"]),math.sin(b["yaw"])
    return local @ np.array([[c,s,0],[-s,c,0],[0,0,1]]) + [b["x"],b["y"],b["z"]]


def project(points, calib):
    p = np.c_[points,np.ones(len(points))] @ np.linalg.inv(np.array(calib["cam_to_velo"])).T
    z=p[:,2]
    xy=p[:,:2]/np.maximum(z[:,None],1e-6)
    x,y=xy.T
    k1,k2,p1,p2,k3=(calib.get("distortion",[])+[0.]*5)[:5]
    r2=x*x+y*y
    radial=1+k1*r2+k2*r2*r2+k3*r2*r2*r2
    distorted=np.c_[x*radial+2*p1*x*y+p2*(r2+2*x*x),
                    y*radial+p1*(r2+2*y*y)+2*p2*x*y,np.ones(len(x))]
    uv=distorted @ np.array(calib["cam_intrinsic"]).T
    return uv[:,:2],z,xy


class Renderer:
    def __init__(self):
        self.clouds={};self.docs={};self.calibs={};self.contexts={}
        self.font=ImageFont.truetype(FONT,19)
        self.small=ImageFont.truetype(FONT,16)

    def document(self,path):
        path=Path(path)
        if path not in self.docs:
            raw=json.loads(path.read_text(encoding="utf-8"))
            boxes=bc.read_lot(path)
            self.docs[path]=(raw,{(b["frame"],b["box_id"]):b for b in boxes})
        return self.docs[path]

    def camera(self,lot,b,corrected):
        if lot not in self.calibs:
            self.calibs[lot]=json.loads(Path(f"data/{lot}/calib.json").read_text(encoding="utf-8"))
        config=self.calibs[lot][b["frame"][:3]]
        width,height=config["meta_info"]["image_size"]
        options=[]
        pts=np.vstack([[b["x"],b["y"],b["z"]],corners(b)])
        for name,calib in config["calib"].items():
            path=Path(f"data/{lot}/cameras/{b['frame']}/{name}.jpg")
            if not path.is_file():continue
            uv,z,xy=project(pts,calib)
            if np.min(z)<.15 or abs(xy[0,0])>1.5 or abs(xy[0,1])>1.2:continue
            cx,cy=uv[0]
            if not (0<=cx<width and 0<=cy<height):continue
            box=uv[1:]
            lo,hi=box.min(axis=0),box.max(axis=0)
            visible=np.maximum(np.minimum(hi,[width,height])-np.maximum(lo,0),0)
            score=visible.prod()/(1+np.linalg.norm((uv[0]-[width/2,height/2])/[width,height]))
            options.append((score,name,path,calib,box))
        if not options:
            im=Image.new("RGB",(500,270),"#222832")
            ImageDraw.Draw(im).text((15,20),"NO CAMERA PROJECTION - do not assume OK",font=self.small,fill="white")
            return im,"none"
        _,name,path,calib,box=max(options,key=lambda x:x[0])
        im=Image.open(path).convert("RGB")
        draw=ImageDraw.Draw(im)
        for a,c in EDGES:
            draw.line([tuple(box[a]),tuple(box[c])],fill=COLORS["current"],width=3)
        bounds=[box.min(axis=0),box.max(axis=0)]
        if corrected:
            other,z,_=project(corners(corrected),calib)
            if np.all(z>.15):
                for a,c in EDGES:draw.line([tuple(other[a]),tuple(other[c])],fill=COLORS["corrected"],width=3)
                bounds.extend([other.min(axis=0),other.max(axis=0)])
        xy=np.array(bounds)
        lo,hi=xy.min(axis=0),xy.max(axis=0)
        cx,cy=(lo+hi)/2
        bw,bh=hi-lo
        cw=max(250,min(width,bw*2.2));ch=max(155,min(height,bh*2.0))
        cw=max(cw,ch*500/270);ch=max(ch,cw*270/500)
        cw=min(cw,width);ch=min(ch,height)
        left=max(0,min(width-cw,cx-cw/2));top=max(0,min(height-ch,cy-ch/2))
        im=im.crop((int(left),int(top),int(left+cw),int(top+ch))).resize((500,270),Image.Resampling.LANCZOS)
        return im,name

    def lidar(self,lot,b,corrected):
        key=lot,b["frame"]
        if key not in self.clouds:
            self.clouds[key]=np.fromfile(f"data/{lot}/lidar/{b['frame']}.bin",dtype="<f4").reshape(-1,4)
        pts=self.clouds[key]
        c,s=math.cos(b["yaw"]),math.sin(b["yaw"])
        dx,dy=pts[:,0]-b["x"],pts[:,1]-b["y"]
        u,v=c*dx+s*dy,-s*dx+c*dy
        lu,lw=b["l"]/2+1.1,b["w"]/2+1.0
        low,high=bc.base(b)-.8,b["z"]+b["h"]/2+.7
        keep=(abs(u)<=lu)&(abs(v)<=lw)&(pts[:,2]>=low)&(pts[:,2]<=high)
        u,v,z=u[keep],v[keep],pts[keep,2]
        inside=(abs(u)<=b["l"]/2)&(abs(v)<=b["w"]/2)&(abs(z-b["z"])<=b["h"]/2)
        ims=[]
        for side in (False,True):
            im=Image.new("RGB",(335,270),"#09121b");d=ImageDraw.Draw(im)
            def pixel(x,y):
                return (int(18+(x+lu)/(2*lu)*299),int(248-(y-(low if side else -lw))/(high-low if side else 2*lw)*214))
            xs,ys=u,z if side else v
            mask=np.ones(len(u),dtype=bool) if not side else abs(v)<=b["w"]/2+.35
            for i in np.flatnonzero(mask):
                p=pixel(xs[i],ys[i]);color=(119,218,255) if inside[i] else (112,124,139)
                d.ellipse((p[0]-1,p[1]-1,p[0]+1,p[1]+1),fill=color)
            def rect(box,color):
                ddx,ddy=box["x"]-b["x"],box["y"]-b["y"]
                offu,offv=c*ddx+s*ddy,-s*ddx+c*ddy
                if side:
                    a=pixel(offu-box["l"]/2,box["z"]+box["h"]/2)
                    e=pixel(offu+box["l"]/2,box["z"]-box["h"]/2)
                    d.rectangle((*a,*e),outline=color,width=3)
                else:
                    cor=corners(box)[:4,:2]-[b["x"],b["y"]]
                    local=cor@np.array([[c,-s],[s,c]])
                    points=[pixel(*p) for p in local]
                    d.line([*points,points[0]],fill=color,width=3)
            rect(b,COLORS["current"])
            if corrected:rect(corrected,COLORS["corrected"])
            d.text((10,4),"SIDE (u,z)" if side else "TOP (u,v), head ->",font=self.small,fill="white")
            d.text((10,250),f"span {2*lu:.1f} m"+(f" | z {low:.1f}..{high:.1f}" if side else ""),font=self.small,fill="#b0bac6")
            ims.append(im)
        return ims

    def card(self,row,index):
        _,mapping=self.document(row["source"])
        b=mapping[row["frame"],row["box_id"]]
        corrected=None
        path=Path(f"ket-qua/{row['lot']}_fixed.json")
        if row["phase"]=="T4-pass2" and path.is_file():
            corrected=self.document(path)[1].get((row["frame"],row["box_id"]))
        camera,name=self.camera(row["lot"],b,corrected)
        top,side=self.lidar(row["lot"],b,corrected)
        im=Image.new("RGB",(1200,340),"#f1f5f8");d=ImageDraw.Draw(im)
        d.text((10,3),f"#{index:02d} {row['phase']} | {row['lot']} {row['frame']}:{row['box_id']} {row['class']} | {row['range_m']}m {row['points']}pts | {name}",font=self.font,fill="#102a3a")
        d.text((10,30),f"base={row['base']} gap={row['ground_gap']} lwh={b['l']:.2f}/{b['w']:.2f}/{b['h']:.2f} | raw/current GREEN"+(" vs corrected YELLOW" if corrected else "")+f" | flags: {row['suggested_codes'] or '-'}",font=self.small,fill="#263f4d")
        im.paste(camera,(10,61));im.paste(top,(520,61));im.paste(side,(865,61))
        return im


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--queue",type=Path,default=Path("local/review_queue.csv"))
    p.add_argument("--out",type=Path,default=Path("local/review_sheets"))
    p.add_argument("--annotated",type=Path,help="also write full camera images with all final labels; under local/")
    args=p.parse_args()
    if "local" not in args.out.parts:p.error("VF review images must stay under local/")
    rows=list(csv.DictReader(args.queue.open(encoding="utf-8-sig",newline="")))
    args.out.mkdir(parents=True,exist_ok=True)
    renderer=Renderer()
    for start in range(0,len(rows),3):
        board=Image.new("RGB",(1200,340*min(3,len(rows)-start)),"white")
        for offset,row in enumerate(rows[start:start+3]):
            board.paste(renderer.card(row,start+offset+1),(0,offset*340))
        board.save(args.out/f"review-{start+1:02d}-{min(start+3,len(rows)):02d}.jpg",quality=94)
    print(f"Rendered {len(rows)} local camera/Top/Side cards; no reviews are auto-marked.")
    if args.annotated:
        if "local" not in args.annotated.parts:p.error("Annotated VF images must stay under local/")
        annotate_all(renderer,args.annotated)


def annotate_all(renderer,out):
    """Paint geometric label projections; the original camera files are never modified."""
    from html import escape
    palette={"Car":"#ff1744","Truck":"#ff9100","Bus":"#ffd600","Cyclist":"#00f5a0","Pedestrian":"#36adff"}
    links=[];total=0
    for number in range(1,7):
        lot=f"lo{number}"
        path=Path(f"ket-qua/{lot}_fixed.json")
        if not path.is_file():path=Path(f"data/{lot}/prelabel.json")
        doc,mapping=renderer.document(path)
        configs=json.loads(Path(f"data/{lot}/calib.json").read_text(encoding="utf-8"))
        for frame in sorted(doc["frames"]):
            config=configs[frame[:3]]
            for name,calib in config["calib"].items():
                source=Path(f"data/{lot}/cameras/{frame}/{name}.jpg")
                if not source.is_file():continue
                im=Image.open(source).convert("RGB");d=ImageDraw.Draw(im)
                count=0
                for (fr,box_id),b in mapping.items():
                    if fr!=frame:continue
                    uv,z,xy=project(np.vstack([[b["x"],b["y"],b["z"]],corners(b)]),calib)
                    x,y=uv[0]
                    if np.min(z)<.15 or max(abs(xy[0]))>1.5 or not(0<=x<im.width and 0<=y<im.height):continue
                    # Avoid very large distorted edges dominating the local preview.
                    if np.max(abs(xy[1:]))>3:continue
                    box=uv[1:];color=palette[b["label"]]
                    for a,c in EDGES:d.line([tuple(box[a]),tuple(box[c])],fill=color,width=2)
                    tx=max(0,min(im.width-180,float(box[:,0].min())))
                    ty=max(35,min(im.height-25,float(box[:,1].min())-22))
                    label=f"{box_id} {b['label']}"
                    d.rectangle((tx,ty,tx+max(140,len(label)*9),ty+22),fill="#09121b")
                    d.text((tx+3,ty),label,font=renderer.small,fill=color)
                    count+=1
                d.rectangle((0,0,im.width,30),fill="#09121b")
                d.text((10,3),f"{lot} {frame} {name} | final-label projection | approximate camera alignment",font=renderer.font,fill="white")
                target=out/lot/frame/f"{name}.jpg"
                target.parent.mkdir(parents=True,exist_ok=True)
                im.save(target,quality=91)
                links.append((lot,frame,name,count,target.relative_to(out).as_posix()))
                total+=1
    css="body{font:16px Segoe UI,sans-serif;background:#101923;color:#e5edf5;margin:24px}a{color:#60debd}section{display:inline-block;width:440px;vertical-align:top;margin:8px}img{width:440px}h1{font-size:26px}p{max-width:1000px}"
    html="<!doctype html><meta charset='utf-8'><title>DAY25 - Ảnh đã vẽ nhãn local</title><style>"+css+"</style><h1>DAY25 - Ảnh đã vẽ nhãn local</h1><p>Đây là phép chiếu nhãn 3D lên ảnh camera bằng calib có sẵn. Hình học chiếu và kết quả kiểm là xấp xỉ; ảnh vẫn giữ các lỗi lẻ đã ghi QC. Ảnh dữ liệu chỉ nằm trong local/, không đưa vào Git.</p>"
    for lot,frame,name,count,path in links:
        html+=f"<section><a href='{escape(path)}'>{lot} {frame} {name} - {count} hộp chiếu</a><br><a href='{escape(path)}'><img loading='lazy' src='{escape(path)}'></a></section>"
    (out/"index.html").write_text(html,encoding="utf-8")
    print(f"Annotated {total} local camera images -> {out/'index.html'}")


if __name__=="__main__":main()
