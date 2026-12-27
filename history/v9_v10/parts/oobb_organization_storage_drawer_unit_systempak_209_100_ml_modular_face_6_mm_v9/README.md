# Systempak 209 support-free half-lap tile pair, one wide by two tall (6 mm face)

[Test strips](square_fit_gauge.3mf) · [Strip STL](square_fit_gauge.stl) · [Print one pair](working.3mf) · [Pair STL](3dpr.stl) · [A STL](3dpr_a.stl) · [B STL](3dpr_b.stl)

[Pair source](3dpr.scad) · [A source](3dpr_a.scad) · [B source](3dpr_b.scad) · [2 × 2 assembly](example_2x2.scad) · [Gauge source](square_fit_gauge.scad)

![A and B tile assembly](example_2x2.png)

Print 3dpr.stl for both A and B together, flat as supplied, supports off. For individual reprints use 3dpr_a.stl or 3dpr_b.stl. Each has all four tabs on the bed. Use a 0.20 mm first layer and 0.10 mm layers so the ledge ends exactly at 3.00 mm.

The finished square target is 5.20 mm across the flats, matching the laser drawing. Both tile files use 5.60 mm squares with a trial allowance of 0.20 mm per side. Leave slicer XY hole compensation at zero.

Print square_fit_gauge.3mf first with the same filament. It contains two 3 mm strips. Labels show CAD widths in mm. Compare each cooled opening with the laser-cut square in both directions. Stack matching sizes and try the same beam. If another size matches better, set printed_tile.hole_allowance_per_side in v9_profile.yaml to (matching label − 5.20) / 2 and rebuild with python action_make_all.py --part tile-209-6mm.

1. Keep the wide drawer lips at the top. Turn A over left to right so its bed face is towards you. Leave B bed face down. Both long tongues now point up at the left.
2. Arrange B tiles first on one set of checkerboard squares. Lower the A tiles into the gaps, overlapping the exposed B tabs. Alternate A B across the first row and B A across the next. Repeat every 90.5 mm across and 71 mm down. The 3 mm between openings includes the 0.2 mm seam.
3. Align each pair of square holes. Fit a 197 mm beam for 6 mm faces directly through the two 3 mm tabs. Reuse the original beams or print the wider 3 mm gap beam supplied here. Use a 6 mm beam cap at each end. Omit the spacers. Keep the front and rear grids aligned when looking through both faces.

Try one pair side by side and then stacked before latching. Two pairs make a 2 × 2 tile trial with eight drawer bays and four internal joins per face. Leave the outer half-seats open. This is an interior trial only.

[197 mm beam](../../../../parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/cad/snap_beam.stl) · [6 mm beam cap](front_plug_6mm_beam.stl) · [Geometry checks](validation.json)
