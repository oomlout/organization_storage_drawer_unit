"""Render an edited V210 stack and assign Bambu filaments by absolute Z height."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import manifold3d as md
import numpy as np
import trimesh

from openscad_cli import openscad
from presentation.print_kit import CORE, core, geometry, write_entry, bambu_executable


def launcher(folder):
    # The manufacturing stage and its final part folder are siblings.
    script = Path(__file__).resolve()
    try:
        command = "%~dp0" + os.path.relpath(script, folder)
    except ValueError:  # Separate drives in a custom output tree.
        command = str(script)
    batch = f"""@echo off
setlocal
python "{command}" "%~dp0."
if errorlevel 1 (
    echo Could not rebuild the stack. Check the error above.
    if not defined CI pause
    exit /b 1
)
"""
    (folder / "make_layered.bat").write_text(batch, encoding="utf8", newline="\r\n")


def bands(mesh, step):
    """Cut the actual STL, including any edits to the wrapper and part geometry."""
    if step not in (1.5, 3) or not mesh.is_volume or abs(mesh.bounds[0, 2]) > .0001:
        raise ValueError("Expected a closed V210 stack on the bed and a 1.5 or 3 mm material interval")
    top = round(float(mesh.bounds[1, 2]), 4)
    if top > 256 or max(mesh.extents[:2]) > 248.001:
        raise ValueError("The edited stack exceeds the usable P1S build volume")
    rest = md.Manifold(md.Mesh64(np.array(mesh.vertices), np.asarray(mesh.faces, dtype=np.uint64)))
    if rest.status() != md.Error.NoError:
        raise ValueError(f"Cannot separate material bands: {rest.status()}")
    total = 0
    for i in range(int(np.ceil(top / step))):
        low, high = i * step, min((i + 1) * step, top)
        if high < top:
            rest, piece = rest.split_by_plane((0, 0, 1), high)
        else:
            piece = rest
        if piece.is_empty():
            continue
        data = piece.simplify(1e-6).to_mesh64()
        layer = trimesh.Trimesh(data.vert_properties[:, :3], data.tri_verts, process=False)
        if not layer.is_volume or layer.bounds[0, 2] < low-.0001 or layer.bounds[1, 2] > high+.0001:
            raise ValueError(f"Invalid volume at {low:g} to {high:g} mm")
        total += layer.volume
        yield low, high, (2 if i % 2 == 0 else 4), layer
    if not np.isclose(total, mesh.volume, rtol=.00001):
        raise ValueError("Material bands do not reproduce the rendered stack")


def project(folder, stl, target):
    """One build item keeps every colour volume registered above the previous one."""
    ET.register_namespace("", CORE)
    spec = json.loads((folder / "assembly.json").read_text())
    step = spec["face_mm"] / 2
    mesh = trimesh.load_mesh(stl)
    mesh.apply_translation(np.r_[-mesh.bounds[:, :2].mean(axis=0), 0])
    model_path = "3D/3dmodel.model"
    config_path = "Metadata/model_settings.config"
    profile_path = "Metadata/project_settings.config"
    with ZipFile(folder / "working.3mf") as base:
        model = ET.fromstring(base.read(model_path))
        config = ET.fromstring(base.read(config_path))
        profile = json.loads(base.read(profile_path))
        headers = {p:base.read(p) for p in base.namelist() if p not in (model_path,config_path,profile_path)}
    for slot, material, colour in ((2,"PLA","#00B1B7"),(4,"PETG","#000000")):
        if profile["filament_type"][slot-1] != material or profile["filament_colour"][slot-1] != colour:
            raise ValueError(f"Expected {colour} {material} in project filament {slot}")
    # Keep the tower right of centred panels and above the horizontal fit set.
    profile.update(layer_height="0.1", initial_layer_print_height="0.2", enable_prime_tower="1",
                   wipe_tower_x=["197"], wipe_tower_y=["165"])
    if spec["kind"] in ("plug","fit_set"):
        profile.update(enable_support="1",support_type="normal(auto)",support_on_build_plate_only="0")
    title = model.find(core("metadata")+"[@name='Title']")
    title.text += " - layered"
    resources = model.find(core("resources"))
    build = model.find(core("build"))
    resources.clear()
    build.clear()
    plate = config.find("plate")
    config.clear()
    for instance in plate.findall("model_instance"):
        plate.remove(instance)
    plate.find("metadata[@key='plater_name']").set("value", f"PLA 2 / PETG 4 every {step:g} mm")
    obj = ET.SubElement(config,"object")
    ET.SubElement(obj,"metadata",key="name",value=title.text)
    ET.SubElement(obj,"metadata",key="extruder",value="2")
    stat = ET.SubElement(obj,"metadata")
    components = ET.Element(core("components"))
    faces = 0
    count = 0
    for count, (low, high, slot, piece) in enumerate(bands(mesh, step), 1):
        key = str(count)
        volume = ET.SubElement(resources,core("object"),id=key,type="model")
        volume.append(geometry(piece))
        ET.SubElement(components,core("component"),objectid=key)
        part = ET.SubElement(obj,"part",id=key,subtype="normal_part")
        label = "Teal PLA" if slot==2 else "Black PETG"
        ET.SubElement(part,"metadata",key="name",value=f"{low:g} - {high:g} mm / {label}")
        ET.SubElement(part,"metadata",key="extruder",value=str(slot))
        ET.SubElement(part,"metadata",key="matrix",value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
        ET.SubElement(part,"mesh_stat",face_count=str(len(piece.faces)),edges_fixed="0",
                      degenerate_facets="0",facets_removed="0",facets_reversed="0",backwards_edges="0")
        faces += len(piece.faces)
    stat.set("face_count",str(faces))
    oid = str(count+1)
    obj.set("id",oid)
    ET.SubElement(resources,core("object"),id=oid,type="model",name=title.text).append(components)
    ET.SubElement(build,core("item"),objectid=oid,printable="1",transform="1 0 0 0 1 0 0 0 1 128 128 0")
    config.append(plate)
    instance = ET.SubElement(plate,"model_instance")
    for key,value in (("object_id",oid),("instance_id","0"),("identify_id","1")):
        ET.SubElement(instance,"metadata",key=key,value=value)
    with ZipFile(target,"w",ZIP_DEFLATED,compresslevel=5) as out:
        for path, data in headers.items():
            write_entry(out,path,data)
        write_entry(out,profile_path,json.dumps(profile,indent=2))
        for path, node in ((model_path,model),(config_path,config)):
            with out.open(path,"w") as stream:
                ET.ElementTree(node).write(stream,encoding="utf-8",xml_declaration=True)
    return count


def validate_layered(path, step, count):
    """Check the tool actually selected for the first printed layer after each interface."""
    from presentation.print_kit import sliced_project
    with sliced_project(path) as (data, tmp):
        plate, = data["sliced_plates"]
        slots = {f["id"] for f in plate["filaments"] if f["main_used_g"] > 0}
        expected = [(round(i*step+.1, 3), 4 if i%2 else 2) for i in range(1, count)]
        changes = []
        z = 0
        first = None
        with (tmp / "plate_1.gcode").open(encoding="utf8",errors="replace") as gcode:
            for line in gcode:
                if line.startswith("; Z_HEIGHT: "):
                    z = float(line.split()[-1])
                elif line.startswith("M620 S") and first is None:
                    if line.split()[1] in ("S1A","S3A"):
                        first = line.split()[1]
                elif z and line.strip() in ("T0","T1","T2","T3"):
                    changes.append((z,int(line[1])+1))
        if data["return_code"] or first != "S1A" or slots != ({2,4} if count>1 else {2}) or changes != expected:
            raise ValueError(f"Unexpected material sequence in {path}: {first}, {slots}, {changes}")
        result = dict(interval_mm=step, start_filament=2, bands=count,
                      changes_after_mm=[round(z-.1,3) for z,_ in changes],
                      warnings=plate["warning_message"])
        path.with_name("layered-validation.json").write_text(json.dumps(result,indent=2)+"\n")


def rebuild(folder):
    with TemporaryDirectory(dir=folder) as tmp:
        mesh = Path(tmp) / "3dpr_layered.stl"
        kit = mesh.with_suffix(".3mf")
        openscad(folder / "3dpr_layered.scad",mesh,"--export-format=binstl")
        count = project(folder,mesh,kit)
        report = kit.with_name("layered-validation.json")
        if Path(bambu_executable()).is_file():
            step = json.loads((folder / "assembly.json").read_text())["face_mm"] / 2
            validate_layered(kit, step, count)
        mesh.replace(folder / mesh.name)
        kit.replace(folder / kit.name)
        if report.exists():
            report.replace(folder / report.name)
        else:
            (folder / report.name).unlink(missing_ok=True)
    print(f"Built 3dpr_layered.stl and 3dpr_layered.3mf with {count} alternating material bands.")


if __name__ == "__main__":
    import sys
    rebuild(Path(sys.argv[1]).resolve())
