"""Dimensioned outlines and drilling maps from the wrap specification."""
from pathlib import Path
from xml.sax.saxutils import escape
import csv,ezdxf
from modular_layout import dimensions


def elevation(p,detail=True):
    w,h,t=p["width"],p["height"],p["stock"]
    ox,oy=p["origin"]
    dx,dy=p["repeat"]
    c,r=p["grid"]
    units=2 if p["settings"]["bin"]=="209" else 1
    def rect(x,y,width,height,fill,radius=0):
        return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}"/>'
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-42 -40 {w+86} {h+84}" font-family="Arial,sans-serif">',
         rect(0,0,w,h,"#cf9864"),rect(t,t,w-2*t,h-2*t,"#e6ece9")]
    for i in range(c):
        for j in range(r):
            x,y=ox+i*dx,oy+j*dy
            col="#008989" if (i+j)%2==0 else "#263943"
            out.append(rect(x-1.3,y,dx+2.6,dy-.2,col))
            for a in range(units):
                sy=y+3+a*dy/units
                height={"209":30.85,"213":54.5,"214":97.5}[p["settings"]["bin"]]
                out.append(rect(x+7,sy,dx-14,height,"#fffdfa",2))
                out.append(rect(x+1.5,sy,dx-3,12,"#fffdfa",1))
                for offset in (dx/2-28,dx/2+13):
                    out.append(rect(x+offset,sy,15,2.5,col))
                if detail:
                    out.append(f'<text x="{x+dx/2}" y="{sy+height/2+3}" font-size="9" text-anchor="middle" fill="#83979a">{i+1} · {j*units+a+1}</text>')
    for m in p["rails"]:
        x,y,s=m["x"],m["y"],m["side"]
        if s:
            end=(0 if s=="left" else w if s=="right" else x,0 if s=="top" else h if s=="bottom" else y)
            out.append(f'<path d="M{x} {y} L{end[0]} {end[1]}" stroke="#f6bc19" stroke-width="8"/>')
        out.append(rect(x-5,y-5,10,10,"#ffcc26" if s else "#485862",2))
        out.append(rect(x-1.8,y-1.8,3.6,3.6,"#1d313a"))
    for i,(x,y) in enumerate(((6,6),(w-6,6),(w-6,h-6),(6,h-6))):
        out.append(f'<g transform="translate({x} {y}) rotate({90*i})"><path d="M0 37V0H37" stroke="#fec601" fill="none" stroke-width="15" stroke-linejoin="round"/><circle cx="30" r="3.3" fill="#233840"/><circle cy="30" r="3.3" fill="#233840"/></g>')
    out.extend([f'<path d="M0 -15v-9 M0 -20H{w} M{w} -15v-9 M-15 0h-9 M-20 0V{h} M-15 {h}h-9" fill="none" stroke="#405461" stroke-width="1.2"/>',
                f'<g text-anchor="middle" font-weight="bold" font-size="14" fill="#253944"><text x="{w/2}" y="-25">{w:g} mm</text><text transform="translate(-25 {h/2}) rotate(-90)">{h:g} mm</text></g></svg>'])
    return ''.join(out)


def drawings(folder,p):
    (folder/"assembly.svg").write_text(elevation(p),encoding="utf8")
    doc=ezdxf.new("R2010",units=4)
    for layer,col in (("OUTLINE",7),("CROSS_DOWEL_10",3),("PILOT_CENTRES",1),("ANNOTATION",5)):
        doc.layers.new(layer,dxfattribs={"color":col})
    model=doc.modelspace()
    width=max(b["length"] for b in p["boards"])
    d=p["depth"]
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width+50}mm" height="{4*(d+48)+50}mm" viewBox="0 0 {width+50} {4*(d+48)+50}" font-family="Arial,sans-serif" fill="#18353e">',
         '<text x="20" y="15" font-size="10" font-weight="bold">PLYWOOD  /  12 mm stock    ·    dimensions in mm</text>']
    with (folder/"cuts.csv").open("w",newline="") as f,(folder/"drilling.csv").open("w",newline="") as g:
        cuts=csv.writer(f)
        marks=csv.writer(g)
        cuts.writerow(["board","qty","length_mm","depth_mm","thickness_mm","material"])
        marks.writerow(["board","operation","from_left_or_top_mm","from_front_mm","depth_mm","diameter_mm"])
        for i,b in enumerate(p["boards"]):
            u=b["length"]
            label=b["side"]
            cuts.writerow([label,1,u,d,b["thickness"],"plywood"])
            y=i*(d+48)
            model.add_lwpolyline([(0,y),(u,y),(u,y+d),(0,y+d)],close=True,dxfattribs={"layer":"OUTLINE"})
            model.add_text(label.upper(),height=6,dxfattribs={"layer":"ANNOTATION"}).set_placement((12,y+d/2))
            out.append(f'<g transform="translate(20 {y+43})"><text y="-9" font-size="9" font-weight="bold">{label.upper()}    /    {u:g} × {d:g}    /    FRONT EDGE</text><rect width="{u}" height="{d}" fill="#f4e4ce" stroke="#293f48" stroke-width=".5"/>')
            for cross in (True,False):
                z=b["cross_z"] if cross else b["pilot_z"]
                for x in b["cross" if cross else "pilots"]:
                    for v in (z,d-z):
                        if cross:
                            model.add_circle((x,y+d-v),5,dxfattribs={"layer":"CROSS_DOWEL_10"})
                            marks.writerow([label,"barrel through",x,v,12,10])
                            marks.writerow([label,"edge bore at 6 mm midline",x,0 if v==z else d,23,6.6])
                        else:
                            model.add_point((x,y+d-v),dxfattribs={"layer":"PILOT_CENTRES"})
                            marks.writerow([label,"pilot to match screw on scrap",x,v,8,"test"])
                        out.append(f'<circle cx="{x}" cy="{v}" r="{5 if cross else 2}" fill="{"#007f82" if cross else "#d4552a"}"/>')
                    out.append(f'<text x="{x}" y="34" font-size="6" text-anchor="middle">{x:g}</text>')
            out.append(f'<text x="{u/2}" y="108" font-size="9" text-anchor="middle">0 at {"left" if label in ("top","bottom") else "top"} in front view</text></g>')
    out.append(f'<text x="20" y="{4*(d+48)+27}" font-size="7">Teal Ø10 cross holes at 16 from each edge. Orange pilot centres at 14. See drilling.csv for edge bores.</text></svg>')
    (folder/"cuts.svg").write_text("".join(out),encoding="utf8")
    doc.saveas(folder/"cuts.dxf")
