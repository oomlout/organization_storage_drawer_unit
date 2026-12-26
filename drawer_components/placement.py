"""One assembly through-view drives CAD, fit checks, the BOM and Blender."""
from collections import Counter
from itertools import combinations
import json
import numpy as np
import trimesh
from scipy.spatial.transform import Rotation
from shapely.geometry import box
from mesh_checks import solid,drawer_sweeps
from manufacturing import beam_host
import working_scad as cad


def pose(x=0,y=0,z=0,rz=0,flip=False):
    m=np.eye(4)
    m[:3,:3]=Rotation.from_euler("z",rz,degrees=True).as_matrix()
    m[:3,3]=(x,y,z)
    if flip:
        m[:3,0]*=-1
        m[:3,2]*=-1
    return m


def arrange(p,records):
    c,n=p["grid"]
    ox,oy=p["origin"]
    dx,dy=p["repeat"]
    w,h,depth=p["width"],p["height"],p["depth"]
    host=beam_host(records["panel"])
    params=cad.frame_parameters(**host)
    steel=cad.frame_parameters(**cad.wrap_beam_params())
    items=[]
    def add(name,m,colour,bank="both"):
        items.append(dict(name=name,transform=np.round(m[:3],7).tolist(),colour=colour,bank=bank))
    for b in p["boards"]:
        add("ply_"+b["side"],pose(b["x"],b["y"]),"ply")
    for rear in (False,True):
        base=depth-6 if rear else 0
        bank="rear" if rear else "front"
        for i in range(c):
            for j in range(n):
                add("panel",pose(ox+i*dx,oy+j*dy,base+3*(i%2)),"teal" if (i+j+rear)%2==0 else "black",bank)
                if j==0:
                    items[-1]["model"]="installed_top"
        for right in (False,True):
            level=1-((c-1)%2) if right else 1
            index=0
            for length in p["edges"]:
                key=f"edge_{length}"
                x=ox+c*dx+2*p["shift"] if right else ox
                tilt=pose(rz=-records[key]["angle"])
                add(key,pose(x,oy+p["cy"]+p["pitch"]*index,base+3*(level+right),flip=right)@tilt,
                    "black" if index==0 else "teal",bank)
                index+=length
        for k,(x,y) in enumerate(((6,6),(w-6,6),(w-6,h-6),(6,h-6))):
            # Rear brackets use their own handed geometry and swap leg axes.
            add("corner_l_mirror" if rear else "corner_l",
                pose(x,y,depth+4 if rear else -4,k*90-(90 if rear else 0),rear),"yellow",bank)
    for m in p["rails"]:
        x,y,side=m["x"],m["y"],m["side"]
        name="screw_beam" if side else "snap_beam"
        add(name,np.array(cad.beam_to_frame(steel if side else params,dict(x=x,hole_y=y),name)),"graphite")
        if not side:
            items[-1]["model"]="installed_snap"
        for rear in (False,True):
            bank="rear" if rear else "front"
            if side:
                angle=dict(left=180,right=0,top=-90,bottom=90)[side]
                key=("top_rear" if rear else "top") if side=="top" else ("bottom" if side=="bottom" else "side")
                add("mount_"+key,pose(x,y,depth+6 if rear else -6,angle+(180 if rear else 0),rear),"yellow",bank)
                arm=records["mount_"+key]
                items[-1]["wing_screw"]=[arm["reach"]+arm["wrap"]["wing_clearance"]+arm["wrap"]["wing"]+.75,
                                         0,arm["wrap"]["flange"]+arm["wrap"]["pilot_depth_position"]]
            else:
                ext=params["front_plug"]["outer_y"]-6
                add("plug",pose(x,y,depth+ext if rear else -ext,90,rear),"graphite",bank)
    if Counter(v["name"] for v in items if not v["name"].startswith("ply_"))!=p["bom"]:
        raise ValueError("Assembly counts disagree with the print schedule")
    return items


def fit(folder,p,records,items):
    import manifold3d as md
    models={k:solid(folder/(k+".stl")) for k in {m.get("model",m["name"]) for m in items}
            if not k.startswith("ply_")}
    if sum(m.get("model")=="installed_top" for m in items)!=p["trim"]["panels"]:
        raise ValueError("Check the trimmed top row on both faces")
    if abs(models["installed_top"].bounding_box()[1]-p["trim"]["cut_y"])>.001:
        raise ValueError("The top panel still has projecting keys")
    for b in p["boards"]:
        models["ply_"+b["side"]]=md.Manifold.cube((b["width"],b["height"],p["depth"]))
    params=cad.frame_parameters(**beam_host(records["panel"]))
    spec=records["panel"]["module"]
    tests=[]
    orientations=[]
    for m in items:
        name=m.get("model",m["name"])
        obj=models[name].transform(m["transform"])
        tests.append((name,obj))
        orientations.append(tuple(np.array(m["transform"])[:,:3].flatten()))
        if m["name"]=="panel" and m["bank"]=="front":
            x,y,_=np.array(m["transform"])[:,3]
            for sweep in drawer_sweeps(spec,x,y,params["frame"]):
                tests.append(("passage",sweep))
                orientations.append(())
    bounds=np.array([m.bounding_box() for _,m in tests])
    # Repeated grid relationships need the same boolean intersection only once.
    seen=set()
    total=0
    peak=0
    for i,(a,body) in enumerate(tests):
        low=np.maximum(bounds[i,:3],bounds[:i,:3])
        high=np.minimum(bounds[i,3:],bounds[:i,3:])
        for j in np.where(np.all(high-low>.0001,axis=1))[0]:
            b,other=tests[j]
            if a==b=="passage":
                continue
            total+=1
            key=(a,b,orientations[i],orientations[j],tuple(np.round(bounds[j,:3]-bounds[i,:3],4)))
            if key in seen:
                continue
            seen.add(key)
            overlap=abs((body^other).volume())
            if overlap>.015:
                raise ValueError(f"Clash {a} / {b}: {overlap:.4f} mm3 at {bounds[i]} / {bounds[j]}")
            peak=max(peak,overlap)
    return dict(meshes=True,installed=len(items),passages=len(tests)-len(items),
                candidate_pairs=total,unique_boolean_checks=len(seen),max_intersection_mm3=round(peak,6))
