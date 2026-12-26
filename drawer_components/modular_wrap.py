"""Manufacture a named double-sided unit from independently printable records."""
import json,shutil,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import trimesh
from working_oomp_populate import get_current_options,record_id
from manufacturing import write_json,draw_view,beam_host
from openscad_cli import openscad
from modular_layout import ROOT,dimensions
from drawer_components.placement import arrange,fit
from presentation.print_kit import generate,validate_slice
from action_make_layered import project,validate_layered


def copy_kit(folder,record,export):
    library={record_id(r):r for r in get_current_options()}
    records={k:library[key] for k,key in record["catalog"].items()}
    cad=folder/"cad"
    cad.mkdir()
    for k,key in record["catalog"].items():
        src=Path("parts")/key
        for suffix in ("scad","stl") if export else ("scad",):
            shutil.copyfile(src/("3dpr."+suffix),cad/f"{k}.{suffix}")
        if k.startswith("corner_l"):
            shutil.copyfile(src/"validation.json",cad/f"{k}.json")
    snap=records["snap_beam"]
    with TemporaryDirectory(dir=folder) as t:
        draw_view(Path(t),"snap_beam",dict(beam_host(snap),seated_clip=True,
                  laser_runner_extension=snap["beam"]["extension_mm"]),export)
        for suffix in ("scad","stl") if export else ("scad",):
            shutil.copyfile(Path(t)/f"snap_beam.{suffix}",cad/("installed_snap."+suffix))
    return records


def batches(folder,record,records):
    """A repeat count and exact final plate for each item. No fractional stacks."""
    out=folder/"print"
    out.mkdir()
    jobs=[]
    p=record["plan"]
    for name,total in p["bom"].items():
        src=Path("parts")/record["catalog"][name]
        sheet=name=="panel" or name.startswith("edge_")
        maximum=5 if sheet else dict(plug=52,snap_beam=8,screw_beam=9).get(name,24)
        if name=="mount_side": maximum=12
        for qty,repeats in ((maximum,total//maximum),(total%maximum,1)):
            if not qty or not repeats:
                continue
            label=f"{name}_x{qty}"
            file=label+".3mf"
            if sheet:
                if qty==5:
                    shutil.copyfile(src/"3dpr_layered.3mf",out/file)
                    shutil.copyfile(src/"3dpr_layered.stl",out/(label+".stl"))
                    data=json.loads((src/"layered-validation.json").read_text())
                else:
                    stl=out/(label+".stl")
                    openscad(src/"3dpr_layered.scad",stl,"-D",f"copies={qty}","--export-format=binstl")
                    count=project(src,stl,out/file)
                    if count!=qty:
                        raise ValueError("Layer count mismatch")
                    with TemporaryDirectory(dir=out) as td:
                        test=Path(td)/file
                        shutil.copyfile(out/file,test)
                        validate_layered(test,3,count)
                        data=json.loads((Path(td)/"layered-validation.json").read_text())
                if data["bands"]!=qty or data["interval_mm"]!=3 or data["start_filament"]!=2:
                    raise ValueError("Use 3 mm PLA / PETG bands")
                slot="2 / 4" if qty>1 else "2"
            else:
                slot=1 if name in ("plug","screw_beam","snap_beam") else 3
                with TemporaryDirectory(dir=out) as td:
                    td=Path(td)
                    manifest=generate(td,dict(product_name=label),bom={folder/"cad"/(name+".stl"):(qty,slot)})
                    if len(manifest["plates"])!=1:
                        raise ValueError(f"Reduce plate count for {name}")
                    validate_slice(td)
                    data=json.loads((td/"slice-validation.json").read_text())
                    shutil.copyfile(td/"working.3mf",out/file)
            jobs.append(dict(file=file,part=name,per_plate=qty,runs=repeats,quantity=qty*repeats,
                             slot=str(slot),validation=data,sha256=hashlib.sha256((out/file).read_bytes()).hexdigest()))
    for key,n in p["bom"].items():
        if sum(j["quantity"] for j in jobs if j["part"]==key)!=n:
            raise ValueError("Incomplete print list")
    write_json(out/"jobs.json",jobs)
    return jobs


def body_model(folder,record):
    sku=record["setup"]["bin"]
    source=ROOT/"source_file"/"pots"/sku
    target=folder/"cad"/"pot.scad"
    if source.exists():
        shutil.copyfile(source/"systempak_rectangle.scad",target.with_name("systempak_rectangle.scad"))
        target.write_text((source/"systempak_model.scad").read_text().replace('component="assembled"','component="body"'))
    else:
        from drawer_layout import BINS
        b=BINS[sku]
        h=b["height"]-2
        shutil.copyfile(ROOT/"source_file/pots/214/systempak_rectangle.scad",target.with_name("systempak_rectangle.scad"))
        target.write_text(f'use <systempak_rectangle.scad>\nsystempak("body",86,108,{h},86,109,{h+2},12.9,.85,5.3,2.064,8.7,12);\n')
    openscad(target,target.with_suffix(".stl"),"--export-format=binstl")


def build(folder,record,export):
    from working_scad import wrapped_assembly
    from working_blender import render
    from working_svg import drawings
    p=record["plan"]
    records=copy_kit(folder,record,export)
    items=arrange(p,records)
    write_json(folder/"assembly.json",dict(p,parts=record["catalog"],placements=items))
    wrapped_assembly(folder,p,items,export)
    drawings(folder,p)
    if not export:
        return
    report=fit(folder/"cad",p,records,items)
    print("Verified installed meshes and drawer sweeps",report,flush=True)
    body_model(folder,record)
    print("Rendering assembly with Blender",flush=True)
    render(folder,p,items)
    print("Building Bambu production plates",flush=True)
    jobs=batches(folder,record,records)
    report.update(plates=len(jobs),print_runs=sum(j["runs"] for j in jobs),
                  warnings=[j["file"] for j in jobs if j["validation"].get("warnings")])
    write_json(folder/"validation.json",report)


def verify_published(folder,record):
    """Recheck the existing meshes and plate hashes before refreshing a booklet."""
    p=record["plan"]
    library={record_id(r):r for r in get_current_options()}
    records={k:library[key] for k,key in record["catalog"].items()}
    items=arrange(p,records)
    assembly=json.loads((folder/"assembly.json").read_text(encoding="utf8"))
    if assembly!=dict(p,parts=record["catalog"],placements=items):
        raise ValueError("Layout changed. Rebuild the named assembly first.")
    jobs=json.loads((folder/"print/jobs.json").read_text(encoding="utf8"))
    for job in jobs:
        path=folder/"print"/job["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=job["sha256"]:
            raise ValueError(f"Plate changed after validation: {path}")
    for k,total in p["bom"].items():
        if sum(j["per_plate"]*j["runs"] for j in jobs if j["part"]==k)!=total:
            raise ValueError(f"Check print schedule for {k}")
    from working_scad import validate_trimmed_panel
    validate_trimmed_panel(folder/"cad"/"installed_top.stl")
    result=fit(folder/"cad",p,records,items)
    report=json.loads((folder/"validation.json").read_text(encoding="utf8"))
    report.update(result)
    write_json(folder/"validation.json",report)
    print("Verified published cabinet",record["product_name"],result,flush=True)
