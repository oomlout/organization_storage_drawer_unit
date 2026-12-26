# Plan a double-sided drawer cabinet

Run `python webserver/app.py` from the checkout after [installing the tools](BUILD.md). All saves are local. One name identifies one grid.

## Layered modules

1. Open [Layered modules](http://127.0.0.1:5703/planner/). Choose **New setup** or open a saved cabinet. Give the setup a name such as Workshop 214.
2. Choose Systempak 209, 213 or 214. Enter width and height as drawer counts on **one face**. A 209 tile takes two pots vertically, so choose an even height. Both banks use the same grid.
3. Check capacity, timber size and fixings. Yellow marks show where screw beams fasten to the plywood. Every other position takes a snap beam. A beam serves both banks.
4. Select **Save & build files**. The local builder saves `config/part_details/<full ID>/working.yaml`, runs make-all and reports progress. Reopen the same setup to follow the build. Change the name for a different grid.
5. Open the booklet and the print list in **Build files**. The folder `parts/<full ID>/` includes individual Bambu projects, loose CAD, drawings, drilling coordinates, a Blender scene, five views and the build checks.

### Geometry

The 90.5 mm column pitch gives a 3 mm opening gap and 4.5 mm between nominal 86 mm lips. The 2.8 mm side walls overlap by 2.6 mm in separate planes and stop 0.2 mm short of the neighbouring openings. Place the keys up. Shift alternate columns by 3 mm and fill the open outer seats with edge strips. Use the same through-view when placing the rear bank. Beam holes pair two 3 mm sheets for a 6 mm face and a 197 mm span. Choose a functional plug from the 2.1–3.1 mm trial set if the nominal 2.6 mm stem needs adjustment.

The 209 and 213 tiles repeat at 71 mm, the 214 at 106.5 mm. Three short tiles align with two tall tiles. The builder uses one pot size per cabinet. A 6 × 6 grid of 214s holds 72 open pots in 12 mm plywood. The outside timber dimensions exclude projecting fittings and pot fronts. Allow access on both sides.

### Plywood wrap

Use the [example cut sheet](parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/cut-sheet.pdf) or the sheet for your saved name. The top and bottom span the full width. Fit the two matching sides between them. For Workshop 214, cut two 593 × 209 mm boards and two 644 × 209 mm sides from 12 mm plywood. The timber envelope is 593 × 668 × 209 mm. Use the compact return brackets supplied with these cuts.

Print the usual panels. On **only the top row of each face**, remove both projecting dovetails flush with the straight edge. For the 6 × 6 kit that means 12 panels and 24 tabs. Keep all the lower dovetails. The assembled model shows the trimmed top edge. The return arms and corner grips determine the side spacing. A single short tier of 209 or 213 panels leaves extra room above the panel for side fixings and uses the lower internal returns.

Measure along each board from the left or top in the front view. Drill the paired barrel holes from the broad face and edge bores down the 6 mm centreline. Check the real screw, corner bracket and cross dowel together on scrap. Transfer the wing pilot positions with the assembly square. Only the OUTLINE layer of cuts.dxf is a perimeter cut. The board depths are finished dimensions. Allow for kerf when nesting stock.

## Laser-cut faces

Open the [laser planner](http://127.0.0.1:5703/planner/laser). Laser designs use the dedicated 3 mm face and 203 mm span family.

Choose one bin size and enter the exact width and height of the laser-cut face in millimetres. Square faces use the width for both dimensions. The plywood and corner grips add to the overall size shown in **Assembly**. Choose **Fill max** to fit the largest complete grid, or enter the column and row counts. Editing the face size keeps those counts and redistributes the openings. An oversized grid shows its minimum required face size. The count and capacity include both faces.

**Assembly** and **Wrap** show the beam brackets in blue and the L corners in black. Yellow marks the M3 beam screws and white circles mark M6 fixings. Hover over a fixing to see its centre in millimetres from the top left of the plywood. **Laser face** shows the stepped openings, catches, square holes and grip reliefs. Zoom and drag to inspect. Use the actual hardware as a drilling template.

- The default square uses four identical lengths. A rectangular spiral uses two pairs. Each board is 12 mm thick and 209 mm deep. The top runs from the left outside edge to the inside of the right board. Continue clockwise.
- The [long L](https://github.com/oomlout/oomlout_oobb_part_organize_shelf_unit_version_5/tree/main/navigation_oobb/oobb/part/organize/shelf/bracket/corner_l/12_mm_stock/m6/long_30_mm_offset/19_mm_depth) has a 4 mm plate and a 15 mm grip, 12.2 mm channels, 1.5 mm walls and 30 mm fixing offsets. Use four at the front and the mirror variant at the rear. The edge screw belongs over the continuous board. Leave a crossing screw path empty.
- Face clearance is 0.5 mm on each side. In Assembly, Wrap and assembly.svg the top and left arrows measure between the outer edges of the corner brackets. The bottom and right arrows show the board cut lengths. An 888 mm square face uses four 901 mm boards, measures 913 mm across the timber and spans 916.2 mm including the brackets. Corner clearance is added around the inner grip. Default corner relief reaches 2.1 mm in and extends 32.1 mm along the timber from its inside corner. The upright beam centres sit 9.6 mm inside the plywood edge. The upright doubles keep their original 32.5, 34.5 or 41.5 mm screw spacing. The M6 fixing sits halfway between the screws on the board midline. Where a pair cannot fit, the planner uses the single plywood joint. The top and bottom seam brackets each span two additional square holes 19.2 mm apart, centred on the board length in the front elevation. Their centres sit 13.6 mm inside the top board and 10.5 mm inside the bottom board. Turn the top support beams clockwise a quarter turn and the bottom supports anticlockwise when viewed from the front. Each plywood fixing uses a straight 6.5 mm M6 clearance and each beam retains its countersunk M3 seat.
- The generator centres the full envelope of the tote openings on both axes. The stepped lip stays 20 mm above its square centre. The nearer edge joint clears the L clamp by at least 0.6 mm. End rows follow the selected double bracket pitch. The middle rows share the remaining height with at least 1.8 mm between openings. The spacing panel lists end gaps first and middle gaps second when they differ.
- Multiple columns fill the width between the edge seats. Select a [shared beam](README.md#laser-cut) by the gap between the widest parts of adjacent openings. The calculator shows the quantity for both faces together and links to the matching STL. Gaps from 3 through 15 mm use the nearest whole size, with half millimetres rounded up. For example, an 8.75 mm gap takes the 9 mm beam. The face pitch and square locations retain their exact dimensions. The saved design includes that same part as wide_snap_beam.stl. Above 15 mm each lip has a separate standard runner. A single column stays centred and uses wider screw rails or separate edge supports when needed.
- The read-only spacing panel shows the calculated margins, column and row gaps and fixing insets. All six Systempak bins are 86 mm across. Models 209 to 213 are 109 mm front to back and 29, 29, 35, 40 and 52 mm high respectively. The 550 ml Systempak 214 is 108 mm front to back and 95 mm high. The laser design uses these catalogue envelopes with the stepped lip, tabs and 203 mm beam span. The catalogue does not establish each bin's exact taper, tab or lid clearance. Try one bay before a full sheet.
- Use the beams and caps supplied in the saved laser design in the quantities listed in printing.txt. Use snap_beam.stl, screw_beam.stl and front_plug_square_laser_3mm.stl. Print the bracket files listed in each design's printing.txt. The beam brackets replace the outside screw adapters. Check the upright pitch in printing.txt before reusing a double bracket. Choose and test M6 anchors for the actual stock.

Enter a name and choose **Save & build files**. The name becomes the sixth taxonomy field. Changed designs require a new name. Select a saved design to reopen or rebuild it.

The config/<full OOMP ID>/working.yaml file stores the inputs and resolved plan. Population rechecks folder names and derived dimensions. OOMP materialises a record in parts_source and parts. Each folder includes a front elevation in assembly.svg, a self-contained assembly.scad with both faces, an assembly.json parts list, individual bracket files and the board cuts and fixing locations in printing.txt. Cut face.dxf twice from 3 mm sheet. Align holes in the same through-view. The SVG is an alternative cut path. Apply kerf compensation once in CAM.

Run `python action_make_all.py --part laser-arrays` to rebuild only the saved V210 designs. Earlier saved designs are in [history](history/v9_v10/config).
