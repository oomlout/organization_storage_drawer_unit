"""Catalogue parts for the 6 mm staggered wrap."""
from pathlib import Path
from shutil import copyfile
import os,hashlib
import numpy as np
import trimesh
import working_scad as cad
from modular_layout import ROOT
from manufacturing import write_json,write_solid,draw_view


def build(folder,record,export):
    kind=record["kind"]
    cfg=record["wrap"]
    report=dict(meshes=export)
    if kind.startswith("corner_l"):
        repo=Path(os.environ.get("SHELF_REPO",ROOT.parent/cfg["shelf_repository"]))
        src=repo/"parts"/record["source_id"]
        if not (src/"3dpr.stl").is_file():
            if "SHELF_REPO" in os.environ:
                raise FileNotFoundError(src)
            src=ROOT/"source_file"/"wrap_corners"/record["source_id"]
        report.update(source_id=record["source_id"],repository=cfg["shelf_repository"],
                      sha256=hashlib.sha256((src/"3dpr.stl").read_bytes()).hexdigest())
        for ext in ("scad","stl") if export else ("scad",):
            copyfile(src/f"3dpr.{ext}",folder/f"3dpr.{ext}")
        note="Print flat as supplied. Seat over 12 mm plywood. Fit M6 x 25 screws into 12 mm long M6 cross dowels."
    elif kind=="screw_beam":
        p=cad.wrap_beam_params()
        draw_view(folder,"screw_beam",p,export)
        for ext in ("scad","stl") if export else ("scad",):
            (folder/("screw_beam."+ext)).replace(folder/("3dpr."+ext))
        note="Print on its side. Slide a plain M3 nut into each side pocket before installing the beam. Span 197 mm."
    else:
        write_solid(folder,"3dpr",cad.wrap_mount(**record),export)
        note="Print outer face down. Fit the 5 mm square guide into the panel. Use one M3 x 25 countersunk machine screw and one 4 x 12 pan head wood screw."
    if export:
        mesh=trimesh.load_mesh(folder/"3dpr.stl")
        if not mesh.is_volume or mesh.body_count!=1 or abs(mesh.bounds[0,2])>.001:
            raise ValueError(f"Invalid wrap hardware {kind}")
        if kind.startswith("corner_l") and not np.allclose(mesh.bounds,[[-7.6,-7.6,0],[37.6,37.6,19]],atol=.001):
            raise ValueError("Check shelf corner edition")
        report.update(size_mm=mesh.extents.round(4).tolist(),bodies=1)
    write_json(folder/"assembly.json",dict(bom={"3dpr":1},kind=kind,face_mm=6))
    write_json(folder/"validation.json",report)
    (folder/"printing.txt").write_text(note+"\n")
    (folder/"README.md").write_text(f'# {record["product_name"]}\n\n{note}\n\n[STL](3dpr.stl) · [Bambu](working.3mf) · [CAD](3dpr.scad)\n',encoding="utf8")
