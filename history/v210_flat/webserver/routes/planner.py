"""Local-only design writes. Build in a subprocess to isolate OOMP's working directory."""
import subprocess
import sys
from threading import Lock
from tempfile import TemporaryDirectory
from pathlib import Path
import yaml
from flask import Blueprint, current_app, request, render_template, jsonify, abort, send_from_directory
from drawer_layout import BINS, DEFAULTS, configuration, layout, records, ROOT
from laser_array import preview, validate_plan
from working_scad import laser_face_profile

planner = Blueprint("planner",__name__,url_prefix="/planner")
_build = Lock()
FILES = ("face.dxf","face.svg","assembly.svg","assembly.scad","wide_snap_beam.stl","wide_screw_beam.stl",
         "snap_beam.stl","screw_beam.stl","front_plug_square_laser_3mm.stl",
         "plywood_double_m6.stl","edge_joint_m6.stl","plywood_seam_top_m6.stl",
         "plywood_seam_bottom_m6.stl","corner_l.stl","corner_l_mirror.stl",
         "printing.txt","assembly.json","validation.json","working.yaml")


def root():
    return Path(current_app.config["REPO_ROOT"])


def saved():
    from working_oomp_populate import record_id
    result = []
    for r in records(root()/"config"):
        key = record_id(r)
        files = [name for name in FILES if (root()/"parts"/key/name).is_file()]
        result.append(dict(id=key,settings=r["plan"]["settings"],files=files))
    return result


@planner.get("/")
def index():
    return render_template("planner.html", bins=BINS, defaults=DEFAULTS, designs=saved())


@planner.get("/files/<key>/<filename>")
def download(key,filename):
    if filename not in FILES or key not in {s["id"] for s in saved()}:
        abort(404)
    return send_from_directory(root()/"parts"/key,filename,as_attachment=True)


@planner.post("/preview")
def draw():
    try:
        return jsonify(preview(layout(request.get_json())))
    except ValueError as exc:
        return jsonify(error=str(exc)),400


@planner.get("/beams/<int:gap>.stl")
def joiner_stl(gap):
    from working_oomp_populate import selected_options, record_id
    # The laser planner cuts 3 mm sheet. Face thickness is independent of the gap.
    for option in selected_options("joiner-beams-3mm"):
        if option["beam"]["gap_mm"] == gap:
            return send_from_directory(root()/"parts"/record_id(option),"3dpr.stl",
                                       as_attachment=True,download_name=record_id(option)+".stl")
    abort(404)


@planner.post("/save")
def save():
    if root().resolve() != ROOT:
        return jsonify(error="Build from the project checkout."),403
    if request.remote_addr not in ("127.0.0.1","::1") or request.host.split(":")[0] not in ("localhost","127.0.0.1"):
        return jsonify(error="Save designs from localhost."),403
    if request.headers.get("Origin",request.host_url.rstrip("/")) != request.host_url.rstrip("/"):
        abort(403)
    try:
        doc = configuration(request.get_json())
        validate_plan(doc["plan"],laser_face_profile(doc["plan"]))
    except ValueError as exc:
        return jsonify(error=str(exc)),400
    key = doc["id"]
    parent = root()/"config"
    target = parent/key
    with _build:
        parent.mkdir(exist_ok=True)
        if target.exists():
            if yaml.safe_load((target/"working.yaml").read_text(encoding="utf8")) != doc:
                return jsonify(error="That name already has another design. Choose a new name."),409
        else:
            with TemporaryDirectory(prefix=".saving-",dir=parent) as tmp:
                stage = Path(tmp)/key
                stage.mkdir()
                (stage/"working.yaml").write_text(yaml.safe_dump(doc,sort_keys=False),encoding="utf8")
                stage.rename(target)
        try:
            subprocess.run([sys.executable,str(ROOT/"action_make_all.py"),"--part","laser-"+doc["taxonomy"]["taxonomy_6"]],
                           cwd=root(),check=True,capture_output=True,timeout=360)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
            current_app.logger.error("Laser build failed %s",exc.stderr)
            return jsonify(error="Saved the YAML. Build failed. Retry this name after checking the server log."),500
        return jsonify(next(s for s in saved() if s["id"]==key))
