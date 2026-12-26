# Nine-unit 2 × 7 drawer cabinet

Nine double-sided V9 frames make a six-column, twenty-one-row cabinet on each face. It holds 126 open SystemPAK 209 pots per face, 252 total.

![Stocked plywood cabinet](presentation.jpg)

[Complete editable print kit](working.3mf) · [Plate contents](print-plates.json) · [Editable assembly](assembled.scad) · [Stocked CAD](stocked.scad) · [Exploded CAD](exploded.scad) · [2 × 7 frame files](../oobb_organization_storage_drawer_unit_systempak_209_100_ml_2_column_7_row_v9/README.md)

## Cut and drill

The plywood case measures **617.4 mm wide × 689.5 mm high × 209 mm deep**. Both side panels fit between the top and bottom. The top and bottom finish flush with the outer side faces (0 mm overhang). Cut them to the assembled outside width. The front and rear edges of the plywood align with the frame faceplates. Clip caps, fasteners and pots can project beyond those open edges.

| Piece | Quantity | Finished length × width × thickness, mm |
| --- | ---: | --- |
| Top / bottom | 2 | 617.4 × 209 × 12 |
| Left / right side | 2 | 665.5 × 209 × 12 |
| Inter-tier floor strip | 24 | 209 × 15 × 2 |

Seat the side panels directly against the array. Dry-fit the actual three-frame width before cutting the caps. Leave 0.6 mm above the array. The two inter-tier gaps are 2 mm each. Four narrow strips under each upper frame continue the floor support normally provided by the base. Position each pair 20.5 mm either side of its opening centre. Bond the strip ends to the lower frame's front and rear top edges before tightening the ties.

[Cut list](cut-list.csv) · [Drill schedule](drilling.csv) · [Cap inside face](cap_inside.dxf) · [Side top/bottom end](side_end.dxf) · [Side front/rear edge](side_front_edge.dxf) · [Cap front/rear edge](cap_front_edge.dxf)

## One-piece laser faceplate

[Laser DXF](array_face_laser.dxf) · [3 mm STL](array_face_laser.stl) · [Faceplate fit report](array_face_laser_fit.json)

For 3 mm laser-cut faces, use the 3.00 mm wedge on each V9 snap beam end. Print [cap batch](working_caps_laser_3mm.3mf) once for both faces (306 caps) or use the [single cap](front_plug_square_laser_3mm.stl) for spares. Skip the printed faces and their standard square caps in the main kit.

Each face is **593 × 664.9 × 3 mm**. Cut one face from measured 3 mm sheet, or cut two for a double-sided cabinet. Use the DXF at 1:1 in millimetres and apply your machine’s kerf compensation once. The stepped drawer openings, square stops and beam receivers follow the nine-module layout. The slots across the tier seams clear the aluminium runners. Keep the same top edge up and register both sheets in the same left/right orientation when viewed from the front of the cabinet. The middle beam receivers are offset. The face has 0.2 mm fitting clearance at each plywood side. The square catches retain the pot rim near the end of a level pull. Dry-fit a pot and the sheet before fastening the surround.

## Reuse beams made for 6 mm faces

Use these parts only for V8 beams made for 6 mm faces. Measure between the flat seats, excluding the hooks or guides. The older beams measure 197 mm. Current 203 mm beams fit the 3 mm faces directly. You can mix the two lengths in one cabinet.

[One-beam trial](working_beam_adapter_trial.3mf) · [3 mm spacer](beam_adapter_6mm_to_3mm.stl) · [Long-stem cap](front_plug_6mm_beam.stl) · [Fit and slice checks](beam-adapter-validation.json)

1. Print the trial flat as supplied. It includes two spacers and two caps for one snap beam. Try it on measured 3 mm sheet or a printed face before printing a batch.
2. Slip a spacer over each end of the old beam with the 11.2 mm side vertical. Seat it against the beam shoulder, inside the cabinet. Push the hooks through the faceplate until both clear the outside surface.
3. From outside, push the long cap between the arms. The wide edge of the cap follows the wider side of the beam end. Use the 2.60 mm wedge for this 6 mm stack on either printed or laser-cut faces. Skip the short V9 caps on these beams. Check that the hooks hold and the drawer slides freely.
4. For an older screw beam, preload its nuts and fit the same spacer at each end. Centre the square guide in the spacer. Fit the normal plywood bracket outside with the M3 × 20 screw. No snap cap is needed.

[Snap beam batch](working_beam_adapters_6mm.3mf) supplies 306 spacers and 306 caps for all 153 snap beams. The separate [Screw beam batch](working_screw_beam_spacers_6mm.3mf) supplies 72 more spacers for 36 older corner beams. For a partial conversion, print only two spacers per old beam and two caps per old snap beam. The 209 mm plywood depth and drilling stay the same.

## Screw the frames together

1. Assemble nine standard 2 × 7 frames. Use their normal faceplates and preload the original beam nuts. Fit the runner strips between tiers.
2. Remove the individual adapters at each outer corner of every module, front and rear. Keep the M3 × 20 countersunk beam screws. Seat each bracket in the exposed receivers and reinstall those screws in the beam nuts.
3. Fit eight four-way plates at the interior crossings and eight upright two-beam plywood plates at the side tier seams, counting both faces.
4. Along the top and bottom fit four horizontal two-beam seam plates per cap, counting both faces. Fit one handed single-beam corner plate at each outside corner on each face. The corner plate covers both plywood edges. Its single wood screw enters the cap 6 mm from each outside edge. The top and bottom have different beam offsets. Select left and right while facing the open side you are assembling.

| Printable bracket | Count for front and rear together |
| --- | ---: |
| [plywood corner bottom 10p5 left](plywood_corner_bottom_10p5_left.stl) | 2 |
| [plywood corner bottom 10p5 right](plywood_corner_bottom_10p5_right.stl) | 2 |
| [plywood corner top 22p6 left](plywood_corner_top_22p6_left.stl) | 2 |
| [plywood corner top 22p6 right](plywood_corner_top_22p6_right.stl) | 2 |
| [plywood double](plywood_double.stl) | 8 |
| [plywood seam bottom 10p5](plywood_seam_bottom_10p5.stl) | 4 |
| [plywood seam top 22p6](plywood_seam_top_22p6.stl) | 4 |
| [tee4](tee4.stl) | 8 |

The number in a top or bottom bracket filename gives the distance in millimetres from the beam screw to the inside of the cap. For example, `22p6` means 22.6 mm.

On every tier, centre the first two rows of fixed location stickers **9.65 mm and 20.85 mm below the upper corner beam axis**, respectively. Keep them centred across the faceplate side margin. These positions clear the vertical brackets and the next row of caps. The other rows use the standard frame positions.

![Exploded case and frame array](exploded.jpg)

## Join the four plywood sheets

Each of the four plywood corners uses **three Ø6 × 24 mm dowels and two 3.5 × 30 mm countersunk wood screws**. Total twelve dowels and eight case screws. Along the 209 mm depth, measure 22, 58.5, 104.5, 150.5, 187 mm from the front edge. The sequence is dowel, screw, dowel, screw, dowel.

1. Centre all five bores on the side thickness, 6 mm from either side face. Use the inside cap drawing for the mating centres. Drill the Ø6.1 dowel bores 8 mm into the cap and 17 mm into the side end. This leaves 4 mm of plywood over each blind cap bore and 1 mm total axial allowance for the dowel.
2. Drill Ø4 clearance through the caps at the two screw stations. Countersink the **outside** to Ø7. Drill Ø2.5 pilots 21 mm deep into each side end. Match the countersink to the actual screw head and check the pilot in an offcut of the chosen plywood.
3. Dry-fit the dowels and panels around the array. Seat the dowels in the blind bores, clamp square, then drive the two case screws at each joint from the outside. Insert the array from an open face if the case was built separately.
4. Fasten each of the 24 plywood plates into its marked front or rear edge (16 cap pilots and eight side pilots) with one **3.5 × 16 mm countersunk wood screw** in its Ø2.5 pilot. These plates keep the array from sliding out of the shell. Install the pots after tightening.

![Exploded top-to-side plywood joint](joint-detail.jpg)

The [fit report](validation.json) checks the produced CAD solids, both banks of pots and the added hardware. Structural load capacity, dowel fit and screw holding strength require a physical trial. The [location labels](labels-location.pdf) use a distinct address on each face of the full cabinet. [Contents labels](labels-contents.pdf) · [Label map](label-map.json).
