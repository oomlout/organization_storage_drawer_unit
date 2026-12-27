# Systempak 214 staggered panel (3 mm face)

[STL](3dpr.stl) · [Bambu Studio](working.3mf) · [OpenSCAD](3dpr.scad) · [Adjustable stack](3dpr_layered.scad) · [Rebuild stack](make_layered.bat) · [Stack STL](3dpr_layered.stl) · [Two-material project](3dpr_layered.3mf) · [203 mm default beam](../../../../parts/oobb_organization_storage_drawer_unit_joiner_beam_3_mm_face_3_mm_gap_v210_default/3dpr.stl) · [Mixed face](mixed.3mf)

Print flat as supplied. This piece is 1.5 mm thick. Two mating layers make a 3 mm face at the square. Use a 203 mm beam for the 3 mm column gap and a matching V210 plug.

Use the same panel in every column, with the keys and wide lips at the top. Repeat 90.5 mm across and 106.5 mm down. Lower the keys into the sockets of the panel above before inserting beams.

Alternate the depth by column. Keep all pieces of a column in one plane. The adjacent column sits one sheet forward. Align the squares on both faces and latch each pair of overlapping pads with a beam. Fill each unmatched outer seat with one spacer or a matching border strip.

For the illustrated face use three 209 panels, two 214 panels and three 213 panels. The left edge takes one six-seat strip. The right edge takes two pairs bridging the seams and one spacer at each end. Repeat for the back in the same through-view. Use 24 beams and 48 plugs.

Edit copies in 3dpr_layered.scad (default 5) and keep layer_gap at zero. Run make_layered.bat in the checkout to rebuild 3dpr_layered.stl and 3dpr_layered.3mf. The stack starts with teal PLA on filament 2, then alternates with black PETG on filament 4 every 1.5 mm. Confirm the AMS tray mapping when sending. Use working.3mf for one level.

![Three sizes sharing a single grid](mixed.png)

[Assembly source](mixed.scad)

[Checks](validation.json)
