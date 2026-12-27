# 10-seat border, diagonal (6 mm face)

[STL](../../../../parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/cad/edge_10.stl) · [Bambu Studio](../../../../parts/oobb_organization_storage_drawer_unit_staggered_border_6_mm_face_10_seat_diagonal_v210/working.3mf) · [OpenSCAD](3dpr.scad) · [Adjustable stack](3dpr_layered.scad) · [Rebuild stack](make_layered.bat) · [Stack STL](../../../../parts/oobb_organization_storage_drawer_unit_staggered_border_6_mm_face_10_seat_diagonal_v210/3dpr_layered.stl) · [Two-material project](../../../../parts/oobb_organization_storage_drawer_unit_staggered_border_6_mm_face_10_seat_diagonal_v210/3dpr_layered.3mf)

Print flat as supplied. This piece is 3 mm thick. Two mating layers make a 6 mm face at the square. Use a 197 mm beam for the 3 mm column gap and a matching V210 plug.

This strip joins 10 consecutive beam seats at 35.5 mm pitch. Centre it across a seam to tie panels together. Place the spine on the outside and turn the strip over for the opposite edge. Use the spare layer of the face.

Keep the diagonal orientation on the 256 mm plate. Undo the 45 degree print rotation at assembly.

Edit copies in 3dpr_layered.scad (default 5) and keep layer_gap at zero. Run make_layered.bat in the checkout to rebuild 3dpr_layered.stl and 3dpr_layered.3mf. The stack starts with teal PLA on filament 2, then alternates with black PETG on filament 4 every 3 mm. Confirm the AMS tray mapping when sending. Use working.3mf for one level.

[Checks](validation.json)
