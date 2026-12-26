"""SCAD stage: draw from materialized OOMP records, export, validate and package."""
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import ezdxf
import oobb
import trimesh
import yaml

from presentation import catalogue, scenes
from openscad_cli import openscad
import working_scad as cad
from working_oomp_populate import record_id, selected_options, LASER_CAPS, BEAM_ADAPTERS
from v9_validation import validate_clip_strip, validate_frame, validate_laser_cap, validate_beam_adapter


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
    thing = oobb.get_default_thing(type="drawer_unit_v9")
    cad.draw_frame(thing, **dict(inputs, connector_view="print_layout" if name=="3dpr" else name))
    write_solid(folder, name, thing, export)
    return thing["ai_design"]["expected_bodies"]


def joiner_beam_outputs(folder,record,export):
    from v9_cabinet import solid
    from manifold3d import Manifold
    host, = selected_options(record["reference_frame"])
    cfg = record["beam"]
    gap = cfg["gap_mm"]
    width = cfg["runner_mm"]
    part = cad.shared_snap_beam(host,cfg)
    write_solid(folder,"3dpr",part,export)
    report = dict(meshes=export, **cfg)
    if export:
        path = folder/"3dpr.stl"
        mesh = trimesh.load_mesh(path)
        section = mesh.section(plane_origin=[0,-35,0],plane_normal=[0,1,0])
        if (mesh.body_count!=1 or abs(mesh.bounds[0,2])>.001 or
                abs(section.extents[2]-width)>.001 or abs(section.extents[0]-host["side_runner"]["thickness"])>.001):
            raise ValueError("Invalid shared beam cross-section")
        p = cad.frame_parameters(**host)
        pose = cad.v9_beam_to_frame(p,dict(x=0,hole_y=0),"snap_beam")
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
    write_json(folder/"assembly.json",dict(cfg,bom={"3dpr":1},host=record_id(host)))
    notes = (f"Use one {gap} mm gap beam at each shared column receiver. The runner is {width:g} mm wide. "
             "Print on its side as supplied. Keep the orientation shown in the assembly. "
             "Fit a printed-face cap at each end for printed tiles or a laser cap for cut sheet. "
             "Use the original outer screw beams at the plywood brackets.\n")
    (folder/"printing.txt").write_text(notes,encoding="utf8")
    links = "[Source](3dpr.scad)" + (" · [STL](3dpr.stl) · [Print](working.3mf)" if export else "")
    (folder/"README.md").write_text(f"# {record['product_name']}\n\n{links}\n\n{notes}\n"
        f"[Caps](../{record_id(host)}/README.md) · [Checks](validation.json)\n",encoding="utf8")


def laser_drawings(folder, p):
    targets = [("front_laser_2d", "front_laser"), ("receiver_laser", "receiver_3_0")]
    for name, source in targets:
        cut = "projection(cut=true) translate([0,0,-0.1])" if name=="receiver_laser" else "projection(cut=false)"
        scad = folder / (name+".scad")
        scad.write_text(cut+" { include <"+source+".scad>; }\n")
        dxf = scad.with_suffix(".dxf")
        openscad(scad, dxf)
        doc = ezdxf.readfile(dxf)
        doc.dxfversion="AC1024"
        doc.units=4
        doc.header["$MEASUREMENT"]=1
        doc.layers.new("CUT", dxfattribs={"color":1})
        for entity in doc.modelspace():
            entity.dxf.layer="CUT"
        doc.saveas(dxf)
    return targets


def frame_notes(folder, p, joiner_id):
    q=p["frame"]
    meta=dict(version=9,variant=p["variant"],part_role="frame",container=p["container"],
              grid_per_face=[p["column"],p["row"]],drawer_sides=2,drawer_count=q["drawer_count"],
              frame_envelope_mm=[q["width_total"],q["height_total"],q["assembled_depth"]],
              printed_face_depth_mm=max(f["envelope"][2] for f in q["floor_support_features"]),
              panel_thickness_mm=p["panel_thickness"],inside_span_mm=p["rail_length"],bom=p["bom"],print_batches=p["print_batches"],
              cap_quantities=p["cap_quantities"],frame_mounts=p["frame_mounts"],
              stop_profile=p.get("face_stop_profile","plywood_floor_support"))
    if "laser_cap" in p:
        meta["laser_cap"] = p["laser_cap"]
    if p["taxonomy_5"] == "systempak_209_100_ml":
        meta["compatible_joiner_part"]=joiner_id
    write_json(folder/"assembly.json",meta)
    lines=[f"V9 {p['tray_name']} / {p['variant']} per face / {q['drawer_count']} pots total",
           "Print front.stl and back.stl once each, outside face down. Keep the handed faces in their supplied orientations.",
           "Print each of these batches ONCE, in the supplied orientation:"]
    lines += [f"  {n}.stl  ({b['count']} x {b['component']})" for n,b in p["print_batches"].items()]
    lines += ["Individual component STLs are spares. 3dpr is a quantity overview; assembled is a reference.",
              "Fit M3 nuts through the side openings in the screw beams before closing the frame.",
              "Seat beams on the inside face. Fit the friction caps and screw adapters from outside.",
              f"Use {p['bom']['M3_nut']} M3 nuts and {p['bom']['M3_countersunk_screw_20_mm']} M3 x 20 countersunk screws for the beam mounts.",
              "Fit square caps to any snap mounts. The four outer screw beams accept the joining brackets.",
              "The enclosure supplies the bottom floor. Install identical pots from both faces.",
              "Laser alternative: cut front_laser_2d.dxf twice from measured 3 mm sheet. Keep receiver X positions aligned.",
              "Laser catches have square edges. Test sample_71.stl and a front cap in receiver_3_0.stl or a receiver_laser.dxf offcut before making a full frame."]
    if "laser_cap" in p:
        lines.append(catalogue.laser_cap_note(p["laser_cap"]))
    if p["taxonomy_5"] == "systempak_209_100_ml":
        lines.append(f"Use the beam-mounted joining brackets from the separate {joiner_id} part.")
    (folder/"printing.txt").write_text("\n".join(lines)+"\n",encoding="utf-8")
    return meta


def frame_outputs(folder, inputs, export, joiner_id):
    p=cad.frame_parameters(**inputs)
    names=["3dpr","assembled","front","back","front_laser","front_plug","front_plug_square",
           "screw_adapter","snap_beam","screw_beam","receiver_3_0","sample_71",
           *p["print_batches"]]
    counts={n:draw_view(folder,n,inputs,export) for n in names}
    cuts=laser_drawings(folder,p)
    meta=frame_notes(folder,p,joiner_id)
    if "laser_cap" in p:
        laser_cap_outputs(folder, folder, p, export)
    if export:
        report=validate_frame(folder,p,counts,cuts)
        write_json(folder/"validation.json",report)
        scene=folder/"assembly_preview.scad"
        scene.write_text("rotate([-90,0,0]) { import(\"assembled.stl\"); }\n")
        openscad(scene,folder/"assembly_preview.png","--render","--viewall","--autocenter",
                 "--imgsize=1000,750","--projection=o","--camera=210,-330,220,0,0,0")
        scenes.render(folder,p,inputs,meta)


def laser_cap_outputs(folder, host_folder, p, export, units=1):
    from presentation.print_kit import generate as write_kit, validate_slice
    cap = p["laser_cap"]
    name = cap["component"]
    thing = oobb.get_default_thing(type=name)
    cad.draw_component(thing, **dict(p, connector_view=name))
    write_solid(folder, name, thing, export)
    if not export:
        return
    stl = folder / (name + ".stl")
    report = validate_laser_cap(stl, host_folder, p)
    count = cap["count"] * units
    assert count == 2 * p["snap_beam_count"] * units
    with TemporaryDirectory(dir=folder) as tmp:
        kit = Path(tmp)
        manifest = write_kit(kit, dict(product_name="Square caps for 3 mm laser-cut faces"),
                             bom={stl: (count, 1)})
        validate_slice(kit)
        report["plates"] = manifest["plates"]
        report["slice"] = json.loads((kit / "slice-validation.json").read_text())
        os.replace(kit / "working.3mf", folder / cap["kit"])
    write_json(folder / "laser-cap-validation.json", report)


def beam_adapter_outputs(folder, cabinet_folder, record, host, export):
    from presentation.print_kit import generate as write_kit, validate_slice
    adapter = record["beam_adapter"]
    solids, original = cad.cabinet_beam_adapter(adapter, **host)
    for name, thing in solids.items():
        write_solid(folder, name, thing, export)
    if not export:
        return
    # Recreate fit fixtures from the current profile without building or importing history.
    with TemporaryDirectory(dir=folder) as tmp:
        fixtures = Path(tmp)
        draw_view(fixtures, "snap_beam", dict(original, seated_clip=True), True)
        draw_view(fixtures, "screw_beam", original, True)
        report = validate_beam_adapter(folder, folder.parent / record_id(host), cabinet_folder,
                                       fixtures, adapter, cad.frame_parameters(**original))
    spacer = folder / (adapter["spacer"] + ".stl")
    cap = folder / (adapter["cap"] + ".stl")
    ends = adapter["snap_ends"]
    for key, bom in (
        ("trial", {spacer: (2, 1), cap: (2, 1)}),
        ("kit", {spacer: (ends, 3), cap: (ends, 1)}),
        ("screw_kit", {spacer: (adapter["screw_ends"], 3)}),
    ):
        with TemporaryDirectory(dir=folder) as tmp:
            kit = Path(tmp)
            manifest = write_kit(kit, dict(product_name="6 mm beams on 3 mm cabinet faces"), bom=bom)
            validate_slice(kit)
            report[key] = dict(plates=manifest["plates"], slice=json.loads((kit / "slice-validation.json").read_text()))
            os.replace(kit / "working.3mf", folder / adapter[key])
    write_json(folder / "beam-adapter-validation.json", report)


def refresh_laser_caps(stage, folder, record, records, export, joiner_id):
    """Rebuild the caps and guides using existing host meshes, without re-rendering frames."""
    role = record["part_role"]
    host = record if role == "frame" else records[record[role]["host"]]
    p = cad.frame_parameters(**host)
    units = record["laser_cap"]["count"] // host["laser_cap"]["count"]
    laser_cap_outputs(stage, folder.parent / record_id(host), p, export, units)
    if not export:
        return
    if role == "frame":
        meta = frame_notes(stage, p, joiner_id)
        catalogue.write_part(folder, record, meta, catalogue.guide(record, meta),
                             catalogue.inventory(record, meta), output=stage)
    elif role == "array":
        import v9_array
        _, _, _, parts, _ = v9_array.plan(record, host)
        v9_array.write_guide(stage, record, host, p, parts, export)
    else:
        import v9_cabinet
        _, pa, _, _, parts, _ = v9_cabinet.plan(record, host)
        v9_cabinet.write_guide(stage, record, host, p, pa, parts)


def clip_strip_outputs(folder, record, export):
    solids, samples = cad.front_clip_strip(**record)
    for name, solid in solids.items():
        write_solid(folder, name, solid, export)
    meta = dict(version=record["version"], variant=record["variant"], part_role=record["part_role"],
                panel_thickness_mm=record["panel_thickness"], samples=samples,
                production_width_mm=record["front_plug"]["stem_width"],
                bom=dict(front_clip_strip=1, sample_71=1, receiver_3_0=1))
    write_json(folder/"assembly.json", meta)
    if export:
        report = validate_clip_strip(folder, cad.component_parameters(**record), samples)
        write_json(folder/"validation.json", report)
        catalogue.write_clip_strip(folder, record, meta, report, render=True)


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


def retire_previous_outputs(folder, record):
    """Remove only known generated files superseded by the beam-interface revision."""
    patterns = []
    if record["part_role"] == "laser_array":
        patterns = ["native_adapter.scad", "m6_tool.scad"]
        active = {plate["part"] for plate in record["plan"]["plates"]}
        if record["plan"]["runner_extension"]:
            active.add("wide_snap_beam")
        if record["plan"]["screw_extension"]:
            active.add("wide_screw_beam")
        for name in {"edge_joint_m6", "plywood_double_m6", "wide_snap_beam", "wide_screw_beam"} - active:
            patterns.extend([name+".scad",name+".stl"])
    if record["part_role"] == "printed_module":
        patterns = [name + ext for name in ("tile","left","right","top","bottom","corner")
                    for ext in (".scad", ".stl")]
    if record["part_role"] == "frame":
        patterns = ["front_plugs_corner_clearance.*"]
        if record["snap_beam_count"] == 0:
            patterns += ["snap_beams.*", "front_plugs_square.*"]
    if record["variant"] == "joiners":
        patterns = ["joiner_*.scad", "joiner_*.stl", "joiners*.scad", "joiners*.stl",
                    "joiners*.png", "assembly-step-*.jpg", "assembly.html", "assembly.pdf", "presentation.jpg"]
    if record["variant"] == "plywood-joint":
        patterns = ["plywood_joint.scad", "plywood_joint.stl", "plywood_joint.jpg"]
    if record["part_role"] == "cabinet":
        patterns = [
            "plywood_joint.scad",
            "plywood_joint.stl",
            "edge_across.scad",
            "edge_across.stl",
            "frame_drill.dxf",
            "host_assembled.*",
            "host_front.*",
            "host_back.*",
            "m3_socket.*",
            "m3_nut.*",
            "retainer.*",
            "*_outline.scad",
            "edge_across.dxf",
            "edge_upright.dxf",
            "edge_upright.scad",
            "edge_upright.stl",
            "tee4.dxf",
        ]
    for pattern in patterns:
        for path in folder.glob(pattern):
            if path.is_file():
                path.unlink()


def generate(part=None,generate_stl=True):
    if generate_stl and not __debug__:
        raise RuntimeError("Run without python -O to enable the manufacturing checks")
    options=selected_options(part)
    from working_oomp_populate import get_current_options
    joiner_id=record_id(next(o for o in get_current_options() if o["part_role"]=="accessory"))
    records={}
    for opt in options:
        folder=Path("parts")/record_id(opt)
        record=yaml.safe_load((folder/"working.yaml").read_text(encoding="utf-8"))["oobb_details"]
        if record!=opt:
            raise ValueError(f"Stale OOMP record for {folder.name}")
        records[record["variant"]]=record
        print(f"Building V{record['version']} {record['variant']}",flush=True)
        with TemporaryDirectory(prefix=".v9-",dir=folder.parent) as tmp:
            stage=Path(tmp)
            if part == BEAM_ADAPTERS:
                import v9_cabinet
                host = next(o for o in get_current_options() if o["variant"] == record["cabinet"]["host"])
                beam_adapter_outputs(stage, folder, record, host, generate_stl)
                if generate_stl:
                    p, pa, _, _, parts, _ = v9_cabinet.plan(record, host)
                    v9_cabinet.write_guide(stage, record, host, p, pa, parts)
            elif part == LASER_CAPS:
                refresh_laser_caps(stage, folder, record, records, generate_stl, joiner_id)
            elif record["part_role"]=="laser_array":
                from laser_array import build
                build(stage,record,generate_stl)
            elif record["part_role"]=="joiner_beam":
                joiner_beam_outputs(stage,record,generate_stl)
            elif record["part_role"]=="staggered":
                from staggered import build
                build(stage,record,generate_stl)
            elif record["part_role"]=="printed_module":
                from printed_module import build
                build(stage,record,generate_stl)
            elif record["part_role"]=="frame":
                frame_outputs(stage,record,generate_stl,joiner_id)
            elif record["part_role"]=="calibration":
                clip_strip_outputs(stage,record,generate_stl)
            elif record["part_role"]=="array":
                from v9_array import build
                build(stage,record,records[record["array"]["host"]],generate_stl)
            elif record["part_role"]=="cabinet":
                from v9_cabinet import build
                build(stage,record,records[record["cabinet"]["host"]],generate_stl)
            else:
                from v9_beam_joints import build
                build(stage,record,records,generate_stl)
            if generate_stl and part not in (LASER_CAPS, BEAM_ADAPTERS) and record["part_role"] != "laser_array":
                from presentation.print_kit import generate as write_kit, validate_slice
                write_kit(stage, record)
                validate_slice(stage)
                if record["part_role"] == "staggered":
                    from action_make_layered import project, validate_layered
                    layered = stage / "3dpr_layered.3mf"
                    count = project(stage, stage / "3dpr_layered.stl", layered)
                    validate_layered(layered, record["module"]["lap_depth"], count)
            publish(stage, folder)
            retire_previous_outputs(folder,record)
        nav=Path("navigation_oobb").joinpath(*(opt[f"taxonomy_{i}"] for i in range(1,9) if f"taxonomy_{i}" in opt))
        nav.mkdir(parents=True,exist_ok=True)
        retire_previous_outputs(nav,record)
        if record["part_role"] in {"cabinet","array","accessory","calibration","laser_array","printed_module","joiner_beam","staggered"}:
            for legacy in ("printing.txt","validation.json","assembly.json"):
                (nav/legacy).unlink(missing_ok=True)
            shutil.copyfile(folder/"working.yaml",nav/"working.yaml")
            rel=Path(os.path.relpath(folder,nav)).as_posix()
            (nav/"README.md").write_text(f"[Part files and assembly guide]({rel}/README.md)\n")
            print(f"Built {folder}",flush=True)
            continue
        shutil.copytree(folder,nav,dirs_exist_ok=True,ignore=shutil.ignore_patterns(
            "working.3mf","print-plates.json","slice-validation.json","README.md","presentation.jpg","assembly-step-*.jpg","assembly.pdf","assembly.html","stocked-*.jpg","labels*.pdf","labels","label-map.json","pot-fit.json"))
        print(f"Built {folder}",flush=True)
    if generate_stl and any(o["part_role"] != "laser_array" for o in options):
        published = [r for r in get_current_options() if (Path("parts")/record_id(r)/"README.md").is_file()]
        catalogue.write_index(Path.cwd(), published)
