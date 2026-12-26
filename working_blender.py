"""Render an editable Blender scene and the assembly photographs."""
import os,shutil,subprocess,json
from pathlib import Path
import yaml
from modular_layout import ROOT


def render(folder,p,items,**kwargs):
    executable=kwargs.get("executable",os.environ.get("BLENDER_EXE",shutil.which("blender")))
    samples=int(kwargs.get("samples",os.environ.get("DRAWER_SAMPLES","16")))
    palette=yaml.safe_load((ROOT/"presentation/palette.yaml").read_text())
    job=dict(samples=samples,palette=palette)
    (folder/"render.json").write_text(json.dumps(job,indent=2))
    proc=subprocess.run([executable,"--background","--factory-startup","--python-exit-code","1",
        "--python",str(ROOT/"presentation/render_wrap.py"),"--",str(folder.resolve())],
        capture_output=True,timeout=1800)
    if proc.returncode:
        raise RuntimeError((proc.stdout+proc.stderr).decode("utf8",errors="replace")[-2000:])
    for name in ("studio","skeleton","exploded","detail","reverse"):
        if not (folder/(name+".jpg")).is_file():
            raise ValueError("Missing Blender output "+name)
