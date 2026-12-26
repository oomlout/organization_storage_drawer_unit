# Drawer unit project guidance

The preferred online name is Martin McDoozle. Preserve actual paths and technical identifiers.

V210 is the only active catalogue. The main workflow uses staggered 3 mm sheets with a 6 mm combined face, a 3 mm opening gap and 197 mm beams. Generate one orientation per pot. The 3 mm laser-cut workflow uses 203 mm beams for 3–15 mm gaps. Never populate a legacy frame to supply beam dimensions.

Maintain modular definitions in config/part_details, with one working.yaml per full ID. Resolve the named setup with modular_layout and use the same plan in the web preview and manufacture. Keep the two shelf corners and the new return mounts distinct. The web planner exposes only layered modules and laser-cut faces.

Always generate in the order `working_oomp_populate` → `working_oomp` → `working_scad` using `python action_make_all.py`. The population source owns the container for every frame, the active grids and accessory compatibility. Edit the responsible source stage, then regenerate the output. Keep solids in `working_scad.py` and subtractive geometry in `working_scad_container_cutout.py`. Use OOBB primitives for fasteners. The shared interface and manufacturing dimensions are in `v210_profile.yaml`.

Run `python -m unittest discover -s tests` for catalogue regressions. Make-all runs actual-mesh fit and kit checks. Each part folder carries its `assembly.json`, `printing.txt`, `validation.json` and loose manufacturing files. Machine setup, build selection and printing instructions are in [BUILD.md](BUILD.md). Make-all generates the landing README and the illustrated guides in the canonical part folders. Edit their sources in [presentation](presentation) before rebuilding.

Keep former version code, releases, tests, prior generated parts and original design notes under [history](history/README.md). Active population, OOMP and SCAD select current V210 records explicitly. The archive is independent of manufacturing and must stay reproducible for historical comparisons.

Publish individual files in their part folders. Keep ZIP archives out of generation and Git.

For every named cabinet, build the assembly guide PDF, printable plywood cut sheet, cut list PDF and CSV, drilling map, full-size patterns and print list from the current plan during make-all. Include the cut list and drawings inside the guide before assembly. Link each download above the main image in the root and kit READMEs. Check the documents, dimensions, quantities and links on a clean build and on a selected-part refresh. Missing or stale workshop files must fail publication.

Generate a single offline `assembly.html` beside the complete `assembly.pdf`. Embed every page, the exact downloadable PDF and the cut and print documents. Keep page navigation, zoom and printing functional without a network connection. Verify page parity, attachments and direct links from the root README, kit README and planner.
