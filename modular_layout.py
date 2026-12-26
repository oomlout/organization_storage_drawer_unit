"""Millimetres, through-view from the front. X right, Y down, Z into cabinet."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import re
import yaml
from oomp_populate_helper import build_oomp_id

ROOT=Path(__file__).resolve().parent
CONFIG=ROOT/"config/part_details"
DEFAULTS=dict(name="Workshop 214",bin="214",columns=6,rows=6)
FAMILY="modular_wrap"
MOUNTS=("side","top","top_rear","bottom")
SIDES=("left","right","top","bottom")


def dimensions():
    return yaml.safe_load((ROOT/"v210_profile.yaml").read_text(encoding="utf8"))


def settings(data):
    if not isinstance(data,dict):
        raise ValueError("Supply a name, pot size, width and height.")
    name=str(data.get("name","")).strip()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9 _-]{0,39}",name):
        raise ValueError("Use 1–40 letters, numbers, spaces, underscores or hyphens for the name.")
    sku=str(data.get("bin","214"))
    if sku not in ("209","213","214"):
        raise ValueError("Choose Systempak 209, 213 or 214.")
    result=dict(name=name,bin=sku)
    for key in ("columns","rows"):
        value=str(data.get(key,""))
        if not value.isdigit() or not 1<=int(value)<=24:
            raise ValueError("Enter whole numbers from 1 to 24 for the drawer grid.")
        result[key]=int(value)
    if sku=="209" and result["rows"]%2:
        raise ValueError("209 panels carry two drawers. Choose an even drawer height.")
    return result


def definition(data):
    d=settings(data)
    slug=re.sub("[ _-]+","_",d["name"].lower()).strip("_")
    record=dict(taxonomy_1="oobb",taxonomy_2="organization",taxonomy_3="storage",taxonomy_4="drawer_unit",
                taxonomy_5=FAMILY,taxonomy_6=slug,taxonomy_7="v210",setup=d,
                oobb_type=FAMILY,run_scad=True,run_solidcraft=False)
    return build_oomp_id(record.copy()),record


def strips(count,per_tile):
    # First minimise unbridged joints, then pieces, then single spacers.
    @lru_cache(None)
    def best(start):
        if start==count:
            return (0,0,0),()
        candidates=[]
        for n in (10,7,6,4,2,1):
            end=start+n
            if end>count:
                continue
            (j,p,s),tail=best(end)
            candidates.append(((j+int(end<count and end%per_tile==0),p+1,s+int(n==1)),(n,)+tail))
        return min(candidates,key=lambda item:item[0])
    return list(best(0)[1])


def plan(data,panel,profile):
    d=settings(data)
    s=panel["module"]
    c,r=d["columns"],d["rows"]
    tiles=r//len(s["opening_tops"])
    rows=tiles*s["rows"]
    dx,dy=s["repeat"]
    cfg=profile["wrap"]
    t=cfg["stock"]
    margin=cfg["side_margin"]
    x0=margin-s["shift"]
    # The arms of a shelf corner occupy the first and last 43.6 mm.
    # On a two-seat frame neither outer seat clears a return wing. Leave
    # extra room at the top just for that frame and use the bottom returns.
    limit=cfg["corner_end"]+cfg["return_half_width"]+cfg["corner_gap"]
    y0=cfg["top_margin"]
    if rows==2:
        y0=max(y0,limit-s["cy"])
    w=2*margin+c*dx
    h=y0+tiles*dy+cfg["bottom_margin"]
    depth=s["span"]+2*s["panel"]
    boards=[]
    # Top and bottom span both uprights. Each opposing pair is interchangeable.
    for name,x,y,bx,by in (("top",0,0,w,t),("right",w-t,t,t,h-2*t),
                           ("bottom",0,h-t,w,t),("left",0,t,t,h-2*t)):
        boards.append(dict(side=name,x=x,y=y,width=bx,height=by,length=max(bx,by),
                           depth=depth,thickness=t))
    rails=[]
    anchors=[]
    edge_rows=set()
    for tile in range(tiles):
        seats=range(tile*s["rows"],(tile+1)*s["rows"])
        candidates=[j for j in seats if limit<=y0+s["cy"]+j*s["row"]<=h-limit]
        if not candidates:
            raise ValueError("No side fixing clears both corner brackets.")
        edge_rows.add(min(candidates,key=lambda j:abs(j-(seats.start+seats.stop-1)/2)))
    for i in range(c+1):
        for j in range(rows):
            x,y=margin+i*dx,y0+s["cy"]+j*s["row"]
            side=None
            if i in (0,c) and j in edge_rows:
                side="left" if i==0 else "right"
            if 0<i<c and j==0 and y0==cfg["top_margin"]:
                side="top"
            if 0<i<c and j==rows-1:
                side="bottom"
            rails.append(dict(x=x,y=y,i=i,j=j,side=side))
            if side:
                offset=dict(left=y,right=y,top=x,bottom=x)[side]
                along=offset-(t if side in ("left","right") else 0)
                anchors.append(dict(x=x,y=y,side=side,along=along,offset=offset,
                                    near=cfg["pilot_depth_position"],far=depth-cfg["pilot_depth_position"]))
    lengths=strips(rows,s["rows"])
    for board in boards:
        name=board["side"]
        inset=cfg["corner_hole_offset"]+t/2-(t if name in ("left","right") else 0)
        board["cross"]=[inset,board["length"]-inset]
        board["pilots"]=[m["along"] for m in anchors if m["side"]==name]
        board["cross_z"]=cfg["cross_dowel_z"]
        board["pilot_z"]=cfg["pilot_depth_position"]
    bom=Counter(panel=2*c*tiles,corner_l=4,corner_l_mirror=4,
                screw_beam=len(anchors),snap_beam=len(rails)-len(anchors),
                plug=2*(len(rails)-len(anchors)))
    for n in lengths:
        bom[f"edge_{n}"]+=4
    for m in anchors:
        side=m["side"]
        if side=="top":
            bom["mount_top"]+=1
            bom["mount_top_rear"]+=1
        else:
            bom["mount_bottom" if side=="bottom" else "mount_side"]+=2
    return dict(settings=d,face=6,stock=t,depth=depth,width=w,height=h,origin=[x0,y0],
                trim=dict(panels=2*c,keys_per_panel=2,projection=s["key_depth"]+s["seam"]/2,
                          cut_y=s["seam"]/2),
                grid=[c,tiles],repeat=[dx,dy],pitch=s["row"],cy=s["cy"],shift=s["shift"],
                count=2*c*r,boards=boards,edges=lengths,rails=rails,anchors=anchors,
                bom={k:v for k,v in bom.items() if v},hardware=dict(m3x25=2*len(anchors),
                m3_nut=2*len(anchors),wood_4x12=2*len(anchors),m6x25=16,cross_dowels=16),
                capacity_ml=2*c*r*int(panel["taxonomy_5"].split("_")[2]))


def hardware(profile):
    cfg=profile["wrap"]
    row=profile["printed_tile"]
    cy=row["top"]+profile["face"]["depth_lip"]+row["seat_below_lip"]
    top=cfg["top_margin"]+cy
    offset=profile["components"]["side_runner"]["offset_x"]
    pitch=profile["beam_datum"]["height"]+profile["face"]["container_clearance"]+profile["face"]["opening_height_extra"]+row["row_gap"]
    parts=[]
    for key in (*("mount_"+s for s in MOUNTS),"screw_beam","corner_l","corner_l_mirror"):
        item=dict(style="ai_version_210",version=210,taxonomy_1="oobb",taxonomy_2="organization",
                  taxonomy_3="storage",taxonomy_4="drawer_unit",taxonomy_5="wrap_hardware",
                  taxonomy_6=key,taxonomy_7="v210",part_role="wrap_hardware",variant="wrap-"+key,
                  kind=key,product_name="V210 · "+key.replace("_"," "),wrap=cfg)
        if key.startswith("mount_"):
            item.update(reach={"mount_side":cfg["side_margin"],"mount_top":top,"mount_top_rear":top,
                               "mount_bottom":cfg["bottom_margin"]+pitch-cy}[key],
                        shift={"mount_top":-offset,"mount_top_rear":offset}.get(key,0))
        if key.startswith("corner_l"):
            item["source_id"]=cfg["corner_id"].replace("corner_l",key)
        parts.append(item)
    return parts
