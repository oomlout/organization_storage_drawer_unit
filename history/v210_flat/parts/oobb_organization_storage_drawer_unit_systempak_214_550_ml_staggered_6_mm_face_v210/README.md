# Systempak 214 staggered panel (6 mm face)

[STL](../../../../parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/cad/panel.stl) · [Bambu Studio](../../../../parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_staggered_6_mm_face_v210/working.3mf) · [OpenSCAD](3dpr.scad) · [Adjustable stack](3dpr_layered.scad) · [Rebuild stack](make_layered.bat) · [Stack STL](../../../../parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/print/panel_x5.stl) · [Two-material project](../../../../parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/print/panel_x5.3mf) · [197 mm default beam](../../../../parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/cad/snap_beam.stl) · [Mixed face](../../../../parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_staggered_6_mm_face_v210/mixed.3mf)

Print flat as supplied. This piece is 3 mm thick. Two mating layers make a 6 mm face at the square. Use a 197 mm beam for the 3 mm column gap and a matching V210 plug.

Use the same panel in every column, with the keys and wide lips at the top. Repeat 90.5 mm across and 106.5 mm down. Lower the keys into the sockets of the panel above before inserting beams.

Alternate the depth by column. Keep all pieces of a column in one plane. The adjacent column sits one sheet forward. Align the squares on both faces and latch each pair of overlapping pads with a beam. Fill each unmatched outer seat with one spacer or a matching border strip.

For the illustrated face use three 209 panels, two 214 panels and three 213 panels. The left edge takes one six-seat strip. The right edge takes two pairs bridging the seams and one spacer at each end. Repeat for the back in the same through-view. Use 24 beams and 48 plugs.

Edit copies in 3dpr_layered.scad (default 5) and keep layer_gap at zero. Run make_layered.bat in the checkout to rebuild 3dpr_layered.stl and 3dpr_layered.3mf. The stack starts with teal PLA on filament 2, then alternates with black PETG on filament 4 every 3 mm. Confirm the AMS tray mapping when sending. Use working.3mf for one level.

![Three sizes sharing a single grid](mixed.png)

[Assembly source](mixed.scad)

[Checks](validation.json)
