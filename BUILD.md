# Build the V210 workshop

Start with the [planning guide](ARRAY_PLANNER.md) to create a named cabinet. A saved grid builds its own folder in `parts`. See [Workshop 214](parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/README.md) for a complete example.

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

Use Blender with Cycles on PATH or set `BLENDER_EXE` to its executable. The booklet uses Windows fonts. The corner stage reads the long M6, 30 mm offset, 19 mm deep pair from the sibling [shelf repository](../oomlout_oobb_part_organize_shelf_unit_version_5) or the path in `SHELF_REPO`. With no checkout it uses the [local copies](source_file/wrap_corners). A missing explicit override fails the build. Corner source IDs and STL hashes travel with the project in `cad`.

## Generate

Run commands in this project. Full generation uses OpenSCAD, Blender and Bambu Studio. Allow time for actual slices and five Cycles views per cabinet.

| Command | Output |
| --- | --- |
| `python webserver/app.py` | Local planner on port 5703 |
| `python action_make_all.py` | All active definitions and saved laser designs |
| `python action_make_all.py --part wrap-workshop_214` | Example cabinet and required hardware |
| `python action_make_all.py --part wraps` | All named modular cabinets |
| `python action_make_all.py --part wrap-hardware` | Screw beam, four mounts and two shelf corners |
| `python action_make_all.py --part v210-6mm` | Printed module family with nominal beam |
| `python action_make_all.py --part laser-arrays` | Saved laser designs |
| `python action_make_all.py --docs-only` | Offline HTML, full PDF, cutting files and guides from published outputs |
| `python -m unittest discover -s tests` | Geometry, population, planner and kit regressions |

Use a fresh output folder with `--output-dir` for trial builds. Use `--no-stl` only in a separate folder for editable CAD previews. Rebuild the complete catalogue after changing shared dimensions. Population reads the checked-in source definitions before OOMP materialises each full ID. SCAD then manufactures the parts, checks geometry and generates print projects. The publication stage makes the illustrated guides and index.

## Prepare a print

For offline use, download `assembly.html` and open it in a browser. The page menu, arrow keys and swipe gestures move between pages. Use **Full PDF** to save the complete booklet and **Workshop files** to save individual cut and print documents. The Bambu projects and CAD models remain separate downloads.

1. Open the cabinet's `print-list.pdf`. Each file in `print/` is a Bambu project. Run each plate the stated number of times. The final shorter stack accounts for the remainder.
2. Map slot 1 to black for beams and plugs, slot 2 to teal PLA, slot 3 to yellow for the brackets and slot 4 to black PETG. Verify the actual AMS tray mapping at the printer. Check materials and profiles on one small stack first.
3. For a separate batch, change `copies` at the top of the panel or edge folder's `3dpr_layered.scad`. Leave `layer_gap = 0`. Run `make_layered.bat` in that folder to rebuild the STL and 3MF. Keep the projects as supplied when using the calculated quantities.
4. Separate cooled stacks at the PLA/PETG interfaces. Use single-material plugs and beams. The installed clip in the assembly is a reference. Print the relaxed snap beam. Check a real pot, two panels and one return bracket on scrap plywood before making a full kit.
