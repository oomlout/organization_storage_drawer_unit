# Build the V210 catalogue

Run `python action_make_all.py` from the checkout. The three stages populate the selected V210 records, materialise the OOMP folders, then build and validate the parts. The default catalogue contains 42 staggered parts and 26 gap beams. Each face thickness has a separate beam family. The 3 mm gap folders end in `_default`. New V210 laser designs saved through the planner are included. Earlier files and generators are in the [archive](history/README.md).

## Set up another machine

The tested toolchain is Python 3.12, OpenSCAD 2026.04.16 with the Manifold backend, OOBB v5, OOMP v5 and Bambu Studio on Windows. Install Bambu Studio under Program Files or put bambu-studio on PATH. Install OpenSCAD and put the directory containing its command-line executable on `PATH`. Use the console executable `openscad.com` on Windows. Install the Python dependencies with the same interpreter you will use to generate parts.

```powershell
python -m pip install -r requirements.txt
```

If OOBB and OOMP are already importable, proceed to the checks below. For a fresh setup, these PowerShell commands put the tested library revisions in a directory alongside this project. Run them from this project folder. Set `PYTHONPATH` in the shell where you run make-all.

```powershell
$cadLib = Join-Path (Resolve-Path ..) 'drawer-cad-libraries'
New-Item -ItemType Directory -Force $cadLib | Out-Null
git clone https://github.com/oomlout/oomlout_oobb_version_5.git "$cadLib/oobb"
git -C "$cadLib/oobb" checkout 09a1e86dac72c1bbc75666dfa249901dfc5794a1
git clone https://github.com/oomlout/oomlout_oomp_version_5.git "$cadLib/oomp"
git -C "$cadLib/oomp" checkout 276231cba29fbbbcc8dd3a45c5dc6564320be858
$env:PYTHONPATH = "$cadLib/oobb;$cadLib/oomp;$env:PYTHONPATH"
```

```powershell
openscad.com --version
python -c "import oobb, oomp, oomp_populate_helper, manifold3d, ezdxf, trimesh"
python -m unittest discover -s tests
```

## Build selection

| Command | Output |
| --- | --- |
| `python action_make_all.py` | All V210 parts, mixed kits, validation reports and catalogue |
| `python action_make_all.py --part v210-3mm` | Staggered parts for 3 mm faces and the default 203 mm beam |
| `python action_make_all.py --part v210-6mm` | Staggered parts for 6 mm faces and the default 197 mm beam |
| `python action_make_all.py --part v210-panels` | Panels, border strips and spacers |
| `python action_make_all.py --part v210-plugs` | Individual plugs and both fit sets |
| `python action_make_all.py --part joiner-beams` | Both face thicknesses for 3 through 15 mm gaps |
| `python action_make_all.py --part joiner-beams-3mm` | All 203 mm beams for 3 mm faces |
| `python action_make_all.py --part joiner-beams-6mm` | All 197 mm beams for 6 mm faces |
| `python action_make_all.py --part laser-arrays` | Saved V210 laser designs |

Use `--no-stl` for a source-only build. Use `--output-dir` to test a separate output tree. See the [assembly guide](ARRAY_PLANNER.md#v210-staggered-panels) for beam selection and face spacing. A full rebuild resets the generated wrappers to five copies. Use the local batch file to keep edits to an individual wrapper.

## Layered prints

To change a stack, edit `copies` in the part's `3dpr_layered.scad` and keep `layer_gap = 0`. Run `make_layered.bat` from that folder in the checkout. The script uses Python with the project dependencies, OpenSCAD on PATH, the local SCAD files, `assembly.json` and the single-level `working.3mf` template. It writes `3dpr_layered.stl` and `3dpr_layered.3mf`. If Bambu Studio is installed, it checks the tool changes in a temporary slice before replacing the outputs. A full catalogue build always performs this check.

Open the layered 3MF as a project to keep its material assignments. The five default sheets use teal PLA (2), black PETG (4), PLA (2), PETG (4) and PLA (2). The material changes every 1.5 mm for a 3 mm face and 3 mm for a 6 mm face. Confirm the physical AMS mapping before sending. Use the single-level project for functional plugs because the material changes run through the stems.
