"""Render an SCAD file without loading the catalogue or the OOBB libraries."""
import shutil
import subprocess


def openscad(source, output, *options):
    exe = shutil.which("openscad.com") or shutil.which("openscad")
    if exe is None:
        raise RuntimeError("Install OpenSCAD with the Manifold backend and add it to PATH")
    result = subprocess.run([exe, "--backend=Manifold", "--hardwarnings", *options,
                             "-o", str(output.resolve()), str(source.resolve())],
                            capture_output=True, text=True, timeout=300)
    if result.returncode or not output.is_file() or not output.stat().st_size:
        raise RuntimeError(f"{source.name} -> {output.name} failed\n{result.stderr}")
