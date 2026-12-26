# 10-seat border, diagonal (3 mm face)

[STL](3dpr.stl) · [Bambu Studio](working.3mf) · [OpenSCAD](3dpr.scad) · [Adjustable stack](3dpr_layered.scad) · [Rebuild stack](make_layered.bat) · [Stack STL](3dpr_layered.stl) · [Two-material project](3dpr_layered.3mf)

Print flat as supplied. This piece is 1.5 mm thick. Two mating layers make a 3 mm face at the square. Use a 203 mm beam for the 3 mm column gap and a matching V210 plug.

This strip joins 10 consecutive beam seats at 35.5 mm pitch. Centre it across a seam to tie panels together. Place the spine on the outside and turn the strip over for the opposite edge. Use the spare layer of the face.

Keep the diagonal orientation on the 256 mm plate. Undo the 45 degree print rotation at assembly.

Edit copies in 3dpr_layered.scad (default 5) and keep layer_gap at zero. Run make_layered.bat in the checkout to rebuild 3dpr_layered.stl and 3dpr_layered.3mf. The stack starts with teal PLA on filament 2, then alternates with black PETG on filament 4 every 1.5 mm. Confirm the AMS tray mapping when sending. Use working.3mf for one level.

[Checks](validation.json)
