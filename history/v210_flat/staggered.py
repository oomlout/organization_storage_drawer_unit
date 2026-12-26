"""Production outputs and mesh checks for flat staggered V210 parts."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import trimesh
from shapely.affinity import rotate, translate
from shapely.geometry import box, Polygon
from working_oomp_populate import selected_options, record_id
import working_scad as cad
from mesh_checks import section
from manufacturing import beam_host,openscad,write_json,write_solid


def bed_position(s, footprint):
    face = s["face"]
    w,h,m = face["bed_width"],face["bed_height"],s["bed_margin"]
    left,top,right,bottom = footprint.bounds
    x,y = (w-right-left)/2,(h-bottom-top)/2
    bed = box(m,m,w-m,h-m).difference(box(0,0,*face["bed_exclusion"]))
    if not bed.covers(translate(footprint,x,y)):
        raise ValueError("Footprint outside the usable build plate")
    return [round(left+x,5),round(top+y,5)]


def check_flat(mesh,profile,record,centres):
    s = record["module"]
    actual = section(mesh,s["lap_depth"]/2)
    if actual.symmetric_difference(profile).area > .015:
        raise ValueError("Printed profile differs from the design")
    if record.get("angle"):
        actual = rotate(actual,-record["angle"],origin=(0,0))
    r = s["hole"]/2
    holes = [Polygon(ring) for ring in actual.interiors if Polygon(ring).area < 2*s["hole"]**2]
    if len(holes)!=len(centres):
        raise ValueError("Unexpected number of closed square holes")
    for x,y in centres:
        square = box(x-r,y-r,x+r,y+r)
        if min(q.symmetric_difference(square).area for q in holes)>.002:
            raise ValueError("Beam square displaced or resized")
    wall = min(h.distance(actual.exterior) for h in holes)
    if wall<1.5-.001:
        raise ValueError("Insufficient wall at a beam")
    if record["kind"]=="panel":
        pitch,height = s["repeat"]
        gap = actual.distance(translate(actual,0,height))
        overlap = actual.intersection(translate(actual,pitch,0)).area
        if abs(gap-s["seam"])>.001 or overlap<100*s["rows"]:
            raise ValueError("Key or overlap outside specification")
        from shapely.geometry import LineString
        lip = s["column_gap"] - s["lip_clearance"]
        shared = actual.intersection(translate(actual,pitch,0))
        for y in s["opening_tops"]:
            mid = y + s["face"]["depth_lip"]/2
            trace = LineString([(-pitch,mid),(2*pitch,mid)])
            widths = [edge.length for edge in actual.intersection(trace).geoms]
            if len(widths)!=2 or not np.allclose(widths,lip,atol=.001):
                raise ValueError("The side walls must reach the adjacent lip clearance")
            if not np.isclose(shared.intersection(trace).length,2*lip-s["column_gap"],atol=.001):
                raise ValueError("Incorrect overlap at the lip")
        return dict(lip_wall_mm=round(lip,4),lip_overlap_mm=round(2*lip-s["column_gap"],4),
                    square_count=len(holes),min_wall_mm=round(wall,4),key_gap_mm=round(gap,4),
                    side_overlap_mm2=round(overlap,3))
    return dict(square_count=len(holes),min_wall_mm=round(wall,4))


def plug_body(host,s,width,scratch):
    part,cap = cad.staggered_plug(host,s,width,trial=width!=host["front_plug"]["stem_width"])
    write_solid(scratch,"cup",part,False)
    # Sample each cardinal direction of the OOBB corner cylinders exactly.
    return (scratch/"cup.scad").read_text().replace("$fn = 50;", "$fn = 64;"),cap


def check_plug(mesh,cap,s):
    if not np.allclose(mesh.extents,[s["cover"],s["cover"],cap["stem_depth"]],atol=.001):
        raise ValueError("Unexpected cover or plug height")
    cross = section(mesh,cap["outer_y"]-s["panel"]/2)
    width = cross.bounds[2]-cross.bounds[0]
    if abs(width-cap["stem_width"])>.001 or abs(cross.centroid.x)>.001:
        raise ValueError("Plug stem measurement failed")
    return dict(stem_mm=round(width,3),cover_mm=s["cover"],free_slot_mm=cap["free_slot_width"],
                arm_spread_per_side_mm=round(cap["seated_spread"],3),
                clearance_at_target_mm=round(5.2-cap["expanded_neck_width"],3))


def export_mesh(path,height,count):
    target = path.with_suffix(".stl")
    openscad(path,target,"--export-format=binstl")
    mesh = trimesh.load_mesh(target)
    if not mesh.is_volume or mesh.body_count!=count or not np.allclose(mesh.bounds[:,2],[0,height],atol=.001):
        raise ValueError(f"Expected {count} closed parts of height {height:g} in {target}")
    return mesh


def fit_set(folder,record,host,scratch,assembly,report,export):
    s = record["module"]
    samples = record["samples"]
    pitch = s["sample_pitch"]
    origin = (len(samples)-1)*pitch/2
    # Each sample also exists in a canonical part folder with the same name.
    lines = []
    report["samples"] = {}
    for i,sample in enumerate(samples):
        name = sample["id"]
        body,cap = plug_body(host,s,sample["stem_mm"],scratch)
        x = i*pitch-origin
        lines.append(f"translate([{x:g},0,0]) {{\n{body}\n}}")
        path = folder/(name+".scad")
        path.write_text(body,encoding="utf8")
        if export:
            mesh = export_mesh(path,cap["stem_depth"],1)
            report["samples"][name] = check_plug(mesh,cap,s)
        assembly["bom"][name]=1
        a=s["cover"]/2
        assembly["plate_positions_mm"][name]=bed_position(s,box(-a,-a,a,a))
        assembly["plate_positions_mm"][name][0]+=x
    if pitch<=s["cover"] or 2*origin+s["cover"]>s["face"]["bed_width"]-2*s["bed_margin"]:
        raise ValueError("Fit set does not fit the plate")
    assembly["samples_left_to_right"] = samples
    return "\n".join(lines),cap["stem_depth"],len(samples)


def mixed_layout(options):
    """Six common pitches. Both sides of the 214 meet a different size."""
    parts = {r["module"].get("sku",r["variant"].split("-")[-1]):r for r in options
             if r["kind"] in ("panel","border","spacer")}
    s = parts["214"]["module"]
    pitch=s["repeat"][0]
    row=s["row"]
    placements=[]
    for i,sku in enumerate(("209","214","213")):
        h=parts[sku]["module"]["repeat"][1]
        for j in range(6//parts[sku]["module"]["rows"]):
            placements.append((sku,i*pitch,j*h,i%2,False))
    # A continuous strip on the left. On the right, bridge the joints and
    # fill the two end positions with individual spacers.
    placements.append(("two_tall",0,s["cy"],1,False))
    for j in (1,3):
        placements.append(("pair",3*pitch+2*s["shift"],s["cy"]+j*row,1,True))
    for j in (0,5):
        placements.append(("spacer",3*pitch,s["cy"]+j*row,1,False))
    return parts,placements


def mixed_example(folder,record,host,scratch,report,assembly,export):
    import json
    from shapely.affinity import scale
    from mesh_checks import solid
    from mesh_checks import check_installed,drawer_sweeps
    from manufacturing import draw_view
    from presentation.print_kit import generate,validate_slice
    from presentation.staggered import elevation
    s=record["module"]
    panel=s["panel"]
    half=s["lap_depth"]
    parts,placements=mixed_layout(selected_options(f"v210-{panel:g}mm"))
    quantities=Counter(k for k,*_ in placements)
    profiles,holes,models={},{},{}
    for key in quantities:
        profiles[key],holes[key]=cad.staggered_profile(parts[key])
        if export:
            path=scratch/(record_id(parts[key])+".scad")
            path.write_text(cad.flat_print(profiles[key],f"{half:g}"))
            export_mesh(path,half,1)
            models[key]=solid(path.with_suffix(".stl"))
    (folder/"mixed.scad").write_text(cad.staggered_assembly(placements,profiles,half),encoding="utf8")
    grid,passages,shapes=[],[],[]
    planes=[[],[]]
    counts=Counter()
    frame=cad.frame_parameters(**host)["frame"]
    for key,x,y,level,flip in placements:
        shape=profiles[key]
        if flip:
            shape=scale(shape,xfact=-1,origin=(0,0))
        shape=translate(shape,x,y)
        planes[level].append(shape)
        shapes.append((key,level,shape))
        for u,v in holes[key]:
            counts[round(x+(-u if flip else u),4),round(y+v,4),level]+=1
        if export:
            body=models[key]
            if flip:
                body=body.rotate((0,180,0)).translate((0,0,half))
            grid.append(body.translate((x,y,level*half)))
            if key.isdigit():
                passages.extend(drawer_sweeps(parts[key]["module"],x,y,frame))
    mounts=sorted((x,y) for x,y,level in counts if level==0)
    seam=min(a.distance(b) for plane in planes for a,b in combinations(plane,2))
    if seam<s["seam"]-.001 or len(mounts)!=24 or len(counts)!=48 or any(
            counts[x,y,k]!=1 for x,y in mounts for k in (0,1)):
        raise ValueError("Each V210 beam needs exactly one sheet in each plane")
    assembly["mixed_per_face"]={record_id(parts[k]):v for k,v in quantities.items()}
    assembly["mixed_beams"]=len(mounts)
    assembly["mixed_plugs"]=2*len(mounts)
    info=dict(shared_beams=len(mounts),minimum_seam_mm=round(seam,4))
    report["mixed"]=info
    elevation(folder,s,shapes,mounts)
    if not export:
        return
    joiner, = (b for b in selected_options(f"joiner-beams-{panel:g}mm")
               if record_id(b) == record["joiner_beam_id"])
    if joiner["beam"]["gap_mm"] != s["column_gap"] or joiner["beam_span_mm"] != s["span"]:
        raise ValueError("Default beam does not match this panel")
    wide=dict(beam_host(joiner),laser_runner_extension=joiner["beam"]["extension_mm"])
    draw_view(scratch,"snap_beam",wide,True)
    cap,_=cad.staggered_plug(host,s,host["front_plug"]["stem_width"])
    write_solid(scratch,"front_plug_square",cap,True)
    info.update(check_installed(grid,mounts,s,host,scratch,passages))
    kit=scratch/"plate"
    kit.mkdir()
    generate(kit,dict(record,product_name=f"V210 mixed face, {panel:g} mm"),
             bom={scratch/(record_id(parts[k])+".stl"):(v,2) for k,v in quantities.items()})
    validate_slice(kit)
    (kit/"working.3mf").replace(folder/"mixed.3mf")
    info["slice"]=json.loads((kit/"slice-validation.json").read_text())


def build(folder,record,export):
    from action_make_layered import launcher
    from presentation.staggered import guide
    s,kind = record["module"],record["kind"]
    host = beam_host(record)
    launcher(folder)
    assembly = dict(face_mm=s["panel"],beam_span_mm=s["span"],kind=kind,
                    column_gap_mm=s["column_gap"],material_interval_mm=s["lap_depth"],
                    supports=False,bom={},plate_positions_mm={},copies=s["copies"])
    if kind == "panel":
        assembly["joiner_beam_id"] = record["joiner_beam_id"]
    report = dict(meshes=export)
    with TemporaryDirectory(dir=folder) as tmp:
        scratch = Path(tmp)
        if kind=="fit_set":
            body,height,count = fit_set(folder,record,host,scratch,assembly,report,export)
        else:
            count=1
            assembly["bom"]["3dpr"]=1
            if kind=="plug":
                body,cap=plug_body(host,s,record["stem_mm"],scratch)
                height=cap["stem_depth"]
                a=s["cover"]/2
                profile=box(-a,-a,a,a)
                assembly.update(stem_mm=record["stem_mm"],delta_mm=record["delta_mm"],cover_mm=s["cover"])
            else:
                profile,centres=cad.staggered_profile(record)
                height=s["lap_depth"]
                body=cad.flat_print(profile,f"{height:g}")
                assembly.update(seats_mm=centres,hole_mm=s["hole"],angle_deg=record.get("angle",0),
                                row_pitch_mm=s["row"],repeat_mm=s.get("repeat"))
            assembly["plate_positions_mm"]["3dpr"]=bed_position(s,profile)
        assembly["part_height_mm"]=height
        source,layered=cad.staggered_source(body,height,s["copies"])
        path=folder/"3dpr.scad"
        path.write_text(source,encoding="utf8")
        (folder/"3dpr_layered.scad").write_text(layered,encoding="utf8")
        if export:
            mesh=export_mesh(path,height,count)
            report.update(size_mm=mesh.extents.round(4).tolist(),bodies=count)
            if kind=="plug":
                report.update(check_plug(mesh,cap,s))
            elif kind!="fit_set":
                report.update(check_flat(mesh,profile,record,centres))
            # The wrapper uses the actual production file, including the plate rotation.
            target=folder/"3dpr_layered.stl"
            openscad(folder/"3dpr_layered.scad",target,"--export-format=binstl")
            stacked=trimesh.load_mesh(target)
            if (not np.allclose(stacked.bounds[:,2],[0,height*s["copies"]],atol=.001) or
                    not np.isclose(stacked.volume,s["copies"]*mesh.volume,rtol=.0001)):
                raise ValueError("Layered source does not repeat the complete part")
            report["stack_height_mm"]=round(float(stacked.extents[2]),4)
        if s.get("sku")=="214":
            mixed_example(folder,record,host,scratch,report,assembly,export)
    write_json(folder/"assembly.json",assembly)
    write_json(folder/"validation.json",report)
    guide(folder,record,assembly,report,export)
