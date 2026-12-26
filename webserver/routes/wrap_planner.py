"""Local named builds, with a live preview and resumable status polling."""
from pathlib import Path
import subprocess,sys
from threading import Thread
from tempfile import TemporaryDirectory
import yaml
from flask import request,jsonify,render_template,send_from_directory,abort
from modular_layout import ROOT,definition,DEFAULTS,FAMILY,dimensions,plan
from working_svg import elevation
from working_oomp_populate import staggered_options,beam_interface
from drawer_layout import BINS

states={}
PUBLIC={".pdf",".jpg",".svg",".dxf",".csv",".blend",".json",".scad",".stl",".3mf",".md",".txt"}


def files(root,key):
    folder=root/"parts"/key
    if not all((folder/name).is_file() for name in ("assembly.pdf","assembly.html")):
        return []
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*")
                  if p.is_file() and (p.suffix in PUBLIC or p==folder/"assembly.html") and not p.is_symlink())


def designs(root):
    result=[]
    for path in sorted((root/"config/part_details").glob("*_modular_wrap_*_v210/working.yaml")):
        source=yaml.safe_load(path.read_text(encoding="utf8"))
        if source.get("oobb_type")!=FAMILY:
            continue
        key,_=definition(source["setup"])
        if key==path.parent.name:
            result.append(dict(id=key,settings=source["setup"],files=files(root,key)))
    return result


def preview(data):
    d=definition(data)[1]["setup"]
    cfg=dimensions()
    panel,=[o for o in staggered_options(cfg,beam_interface(cfg),BINS)
            if o["kind"]=="panel" and o["module"]["sku"]==d["bin"]]
    p=plan(d,panel,cfg)
    return dict(plan=p,svg=elevation(p))


def register(bp,root,lock):
    @bp.get("/")
    def modular():
        return render_template("modular.html",designs=designs(root()),defaults=DEFAULTS)

    @bp.post("/modular/preview")
    def preview_wrap():
        try:
            return jsonify(preview(request.get_json()))
        except ValueError as exc:
            return jsonify(error=str(exc)),400

    @bp.get("/modular/files/<key>/<path:name>")
    def wrap_file(key,name):
        if not any(s["id"]==key and name in s["files"] for s in designs(root())):
            abort(404)
        return send_from_directory(root()/"parts"/key,name,as_attachment=Path(name).suffix not in {".pdf",".jpg",".svg"})

    @bp.get("/modular/status/<key>")
    def status(key):
        row=next((s for s in designs(root()) if s["id"]==key),None)
        if not row:
            abort(404)
        return jsonify(**row,**states.get(key,dict(state="ready" if row["files"] else "saved")))

    @bp.post("/modular/save")
    def save_wrap():
        if root().resolve()!=ROOT or request.remote_addr not in ("127.0.0.1","::1") or request.host.split(":")[0] not in ("localhost","127.0.0.1"):
            return jsonify(error="Build from localhost in the project checkout."),403
        if request.headers.get("Origin",request.host_url.rstrip("/"))!=request.host_url.rstrip("/"):
            abort(403)
        try:
            key,doc=definition(request.get_json())
        except ValueError as exc:
            return jsonify(error=str(exc)),400
        if not lock.acquire(blocking=False):
            return jsonify(error="Another build is running. Open the saved setup to track it."),409
        started=False
        try:
            parent=ROOT/"config/part_details"
            dest=parent/key
            if dest.exists():
                if yaml.safe_load((dest/"working.yaml").read_text(encoding="utf8"))!=doc:
                    return jsonify(error="This name belongs to a different grid. Give this setup a new name."),409
            else:
                with TemporaryDirectory(prefix=".saving-",dir=parent) as tmp:
                    stage=Path(tmp)/key
                    stage.mkdir()
                    (stage/"working.yaml").write_text(yaml.safe_dump(doc,sort_keys=False))
                    stage.rename(dest)
            states[key]=dict(state="building",message="Preparing the hardware")
            def build():
                log=[]
                try:
                    cmd=[sys.executable,"-u",str(ROOT/"action_make_all.py"),"--part","wrap-"+doc["taxonomy_6"]]
                    with subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                          text=True,errors="replace") as proc:
                        for line in proc.stdout:
                            log.append(line)
                            if line.startswith(("Building","Verified","Rendering","Publishing")):
                                states[key]=dict(state="building",message=line.split("{")[0][:100])
                    if proc.returncode or not files(ROOT,key):
                        raise RuntimeError("".join(log)[-600:])
                    states[key]=dict(state="ready")
                except Exception as exc:
                    states[key]=dict(state="error",message=str(exc))
                finally:
                    lock.release()
            Thread(target=build,daemon=True).start()
            started=True
            return jsonify(id=key,settings=doc["setup"],state="building"),202
        finally:
            if not started:
                lock.release()
