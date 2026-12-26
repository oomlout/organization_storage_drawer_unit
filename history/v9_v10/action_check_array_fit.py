"""Verify installed clearances using the shelf repo's actual corner meshes."""
from pathlib import Path
import argparse
import json
import manifold3d as m3d
from drawer_layout import ROOT, records
from working_oomp_populate import record_id, selected_options
from working_scad import frame_parameters, laser_hardware, laser_beam_pose
from v9_cabinet import solid


def check(record, shelf):
    p = record["plan"]
    b = p["bracket"]
    folder = ROOT/"parts"/record_id(record)
    face = solid(folder/"face.stl")
    hardware = {name:solid(folder/(name+".stl"))
                for name in {v["part"] for v in p["plates"]} | {"corner_l","corner_l_mirror"}}
    for name in ("corner_l","corner_l_mirror"):
        original = solid(shelf/"parts"/b["id"].replace("corner_l_", name+"_")/"3dpr.stl")
        if abs(original.volume()-hardware[name].volume()) > .01:
            raise ValueError("Corner snapshot differs from the shelf bracket.")
    W,H,D,t = p["W"],p["H"],p["depth"],p["stock"]
    margin = t+p["settings"]["clearance"]
    front = face.transform([[1,0,0,margin],[0,-1,0,H-margin],[0,0,1,0]])
    rear = front.translate((0,0,D-p["panel"]))
    boards = [m3d.Manifold.cube((a["w"],a["h"],D)).translate((a["x"],a["y"],0)) for a in p["boards"]]
    installed = []
    count = 0
    peak = 0
    def clear(a,b,label):
        nonlocal count,peak
        volume=abs((a^b).volume())
        count+=1
        peak=max(peak,volume)
        if volume > .015:
            raise ValueError(f"{label} clashes by {volume:g} mm3")
    for back in (False, True):
        for name,pose in laser_hardware(p,back):
            obj = hardware[name].transform(pose)
            for other in [front,rear,*boards,*installed]:
                clear(obj,other,name)
            installed.append(obj)
    host, = selected_options("2x7")
    params=frame_parameters(**host)
    host_folder=ROOT/"parts"/record_id(host)
    beams={k:solid(host_folder/(k+".stl")) for k in ["snap_beam","screw_beam"]}
    for kind,key in (("wide_snap_beam","runner_extension"),("wide_screw_beam","screw_extension")):
        if p[key]:
            beams[kind]=solid(folder/(kind+".stl"))
    for m in p["mounts"]:
        k,pose=laser_beam_pose(params,m)
        body=beams[k].transform(pose)
        for part in [front,rear,*installed,*boards]:
            clear(body,part,str(m))
        installed.append(body)
    return dict(variant=record["variant"],installed_checks=count,max_overlap_mm3=peak)


def check_tiles():
    from printed_module import check_beams
    from working_scad import tile_shapes
    record, = selected_options("tile-209")
    folder = ROOT/"parts"/record_id(record)
    spec, _ = tile_shapes(record)
    host, = selected_options(record["reference_frame"])
    joiner, = selected_options(f"joiner-beam-{spec['column_gap']:g}")
    return dict(variant=record["variant"], **check_beams(
        folder, spec, host, ROOT/"parts"/record_id(host), ROOT/"parts"/record_id(joiner)/"3dpr.stl"))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shelf",type=Path,default=ROOT.parent/"oomlout_oobb_part_organize_shelf_unit_version_5")
    args=parser.parse_args()
    print(json.dumps(check_tiles()))
    for item in records():
        print(json.dumps(check(item,args.shelf)))
