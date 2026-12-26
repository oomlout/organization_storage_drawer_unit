"""Build only selected V210 production records from materialized OOMP definitions."""
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import oobb
import trimesh
import yaml

from presentation import catalogue
from openscad_cli import openscad
import working_scad as cad
from working_oomp_populate import beam_interface, get_current_options, record_id, selected_options


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def write_solid(folder, name, thing, export, mode="3dpr"):
    source = folder / (name + ".scad")
    oobb.opsc_make_object(str(source), thing["components"], mode=mode, save_type="none", overwrite=True)
    if export:
        target = source.with_suffix(".stl")
        openscad(source, target, "--export-format=binstl")
        mesh = trimesh.load_mesh(target)
        if not mesh.is_watertight and (mesh.area_faces == 0).any():
            mesh.update_faces(mesh.area_faces > 0)
            mesh.remove_unreferenced_vertices()
            if mesh.is_volume:
                mesh.export(target)
        if not mesh.is_volume:
            raise ValueError(f"Open or inverted mesh in {target.name}")


def draw_view(folder, name, inputs, export):
    thing = oobb.get_default_thing(type="drawer_unit_v210")
    cad.draw_frame(thing, **dict(inputs, connector_view=name))
    write_solid(folder, name, thing, export)
    return thing["ai_design"]["expected_bodies"]


def beam_host(record):
    """Use the same end geometry for standalone beams, plugs and mixed-fit tests."""
    host = beam_interface()
    if "original_beam" in record:
        host = cad.full_depth_beam(record["original_beam"],**host)
    if record["part_role"] == "joiner_beam":
        face, span = record["face_mm"], record["beam_span_mm"]
    else:
        face, span = record["module"]["panel"], record["module"]["span"]
    if host["panel_thickness"] != face or cad.frame_parameters(**host)["rail_length"] != span:
        raise ValueError("Face thickness and beam geometry disagree")
    return host


def joiner_beam_outputs(folder,record,export):
    from mesh_checks import solid
    from manifold3d import Manifold
    host = beam_host(record)
    face, span = record["face_mm"], record["beam_span_mm"]
    cfg = record["beam"]
    gap = cfg["gap_mm"]
    width = cfg["runner_mm"]
    part = cad.shared_snap_beam(host,cfg)
    write_solid(folder,"3dpr",part,export)
    report = dict(meshes=export, face_mm=face, beam_span_mm=span, **cfg)
    if export:
        path = folder/"3dpr.stl"
        mesh = trimesh.load_mesh(path)
        section = mesh.section(plane_origin=[0,-35,0],plane_normal=[0,1,0])
        if (mesh.body_count!=1 or abs(mesh.bounds[0,2])>.001 or
                abs(section.extents[2]-width)>.001 or abs(section.extents[0]-host["side_runner"]["thickness"])>.001):
            raise ValueError("Invalid shared beam cross-section")
        p = cad.frame_parameters(**host)
        pose = cad.beam_to_frame(p,dict(x=0,hole_y=0),"snap_beam")
        installed = solid(path).transform(pose[:3])
        r = host["receiver_hole_width"]/2
        web = host["panel_thickness"]
        plate = Manifold.cube((50,40,web)).translate((-25,-20,0)) - Manifold.cube((2*r,2*r,web+2)).translate((-r,-r,-1))
        overlap = max(abs((installed ^ plate.translate((0,0,z))).volume())
                      for z in (0,p["frame"]["assembled_depth"]-web))
        if overlap > .015:
            raise ValueError(f"Snap obstructs square by {overlap:g} mm³")
        report.update(bodies=mesh.body_count,measured_width_mm=round(float(section.extents[2]),4),
                      face_overlap_mm3=round(overlap,6))
    write_json(folder/"validation.json",report)
    write_json(folder/"assembly.json",dict(cfg,bom={"3dpr":1},face_mm=face,beam_span_mm=span,
                                            is_default=record["is_default"]))
    notes = (f"Use this {span:g} mm span with {face:g} mm faces and a {gap} mm gap between openings. "
             f"The runner is {width:g} mm wide. Print on its side as supplied. "
             f"Fit a {face:g} mm face plug at each end for printed panels. ")
    if record["is_default"]:
        notes += "This is the default gap for V210 panels. "
    if face == 3:
        notes += "For laser-cut faces use laser caps and the outer screw beams at the plywood brackets."
    notes = notes.rstrip()+"\n"
    (folder/"printing.txt").write_text(notes,encoding="utf8")
    links = "[Source](3dpr.scad)" + (" · [STL](3dpr.stl) · [Print](working.3mf)" if export else "")
    (folder/"README.md").write_text(f"# {record['product_name']}\n\n{links}\n\n{notes}\n"
        f"[Checks](validation.json)\n",encoding="utf8")


def publish(stage, folder):
    for entry in list(stage.iterdir()):
        dest = folder / entry.name
        if entry.is_dir() and dest.is_dir():
            previous = stage / (entry.name + ".previous")
            os.replace(dest, previous)
            try:
                os.replace(entry, dest)
            except OSError:
                os.replace(previous, dest)
                raise
            shutil.rmtree(previous)
        else:
            os.replace(entry, dest)


def generate(part=None, generate_stl=True):
    from presentation.print_kit import generate as write_kit, validate_slice
    from action_make_layered import project, validate_layered
    import staggered
    import laser_array

    if generate_stl and not __debug__:
        raise RuntimeError("Run without python -O to enable the manufacturing checks")
    import working_cad
    from types import SimpleNamespace
    from drawer_components import wrap_hardware
    def wrap(*args):
        from drawer_components.modular_wrap import build
        build(*args)
    recipes = SimpleNamespace(get_joiner_beam=joiner_beam_outputs,get_staggered=staggered.build,
                              get_laser_array=laser_array.build,get_wrap_hardware=wrap_hardware.build,
                              get_modular_wrap=wrap)
    for opt in selected_options(part):
        folder = Path("parts") / record_id(opt)
        record = yaml.safe_load((folder/"working.yaml").read_text(encoding="utf8"))["oobb_details"]
        if record != opt or record["version"] != 210:
            raise ValueError(f"Stale V210 OOMP record for {folder.name}")
        role = record["part_role"]
        print(f"Building V210 {record['variant']}", flush=True)
        with TemporaryDirectory(prefix=".v210-",dir=folder.parent) as tmp:
            stage = Path(tmp)
            builder=working_cad.resolve_builder(recipes,dict(oobb_details=dict(oobb_type=role)))
            builder(stage,record,generate_stl)
            if generate_stl and role not in ("laser_array","modular_wrap"):
                write_kit(stage, record)
                validate_slice(stage)
                if role == "staggered":
                    layered = stage / "3dpr_layered.3mf"
                    count = project(stage, stage / "3dpr_layered.stl", layered)
                    validate_layered(layered, record["module"]["lap_depth"], count)
            publish(stage,folder)
        nav = Path("navigation_oobb").joinpath(*(opt[f"taxonomy_{i}"] for i in range(1,9) if f"taxonomy_{i}" in opt))
        nav.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(folder/"working.yaml",nav/"working.yaml")
        rel = Path(os.path.relpath(folder,nav)).as_posix()
        (nav/"README.md").write_text(f"[Part files and assembly guide]({rel}/README.md)\n")
    if generate_stl:
        published = [r for r in get_current_options() if (Path("parts")/record_id(r)/"README.md").is_file()]
        catalogue.write_index(Path.cwd(),published)
