# Drawer unit project guidance

The preferred online name is Martin McDoozle. Preserve actual paths and technical identifiers.

V210 is the only active catalogue. Staggered panels use a 3 mm column gap, alternating depth and overlapping lip walls. Generate one orientation for each pot and face size. The 3–15 mm joiner beams use the shared beam interface directly. Never populate a legacy frame to supply beam dimensions.

Always generate in the order `working_oomp_populate` → `working_oomp` → `working_scad` using `python action_make_all.py`. The population source owns the container for every frame, the active grids and accessory compatibility. Edit the responsible source stage, then regenerate the output. Keep solids in `working_scad.py` and subtractive geometry in `working_scad_container_cutout.py`. Use OOBB primitives for fasteners. The shared interface and manufacturing dimensions are in `v210_profile.yaml`.

Run `python -m unittest discover -s tests` for catalogue regressions. Make-all runs actual-mesh fit and kit checks. Each part folder carries its `assembly.json`, `printing.txt`, `validation.json` and loose manufacturing files. Machine setup, build selection and printing instructions are in [BUILD.md](BUILD.md). Make-all generates the landing README and the illustrated guides in the canonical part folders. Edit their sources in [presentation](presentation) before rebuilding.

Keep former version code, releases, tests, prior generated parts and original design notes under [history](history/README.md). Active population, OOMP and SCAD select current V210 records explicitly. The archive is independent of manufacturing and must stay reproducible for historical comparisons.

Publish individual files in their part folders. Keep ZIP archives out of generation and Git.
