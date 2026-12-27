# V210 drawer arrays

## V210 staggered panels

Choose a [V210 print set](README.md#v210-staggered-panels) by the combined sheet thickness at the beam hole. Both default beams fit the **3 mm column gap** and have a 9.2 mm runner. Their latch seats and spans differ to keep the assembled depth at 209 mm. Both default folder names end in `_default`.

| Face | Sheets at the beam | Default beam |
| --- | --- | --- |
| 3 mm | Two 1.5 mm sheets | [203 mm span](../../parts/oobb_organization_storage_drawer_unit_joiner_beam_3_mm_face_3_mm_gap_v210_default/3dpr.stl) |
| 6 mm | Two 3 mm sheets | [197 mm span](../../parts/oobb_organization_storage_drawer_unit_modular_wrap_workshop_214_v210/cad/snap_beam.stl) |

The 90.5 mm column pitch leaves 4.5 mm between centred pot lips. Each 2.8 mm side wall reaches across the seam and stops 0.2 mm short of the neighbouring opening. The walls overlap by 2.6 mm in separate depth planes. The opening stays 87.5 mm wide. Keep the earlier 92.5 mm panels in their own array.

1. Keep the keys at the top of every panel. Join panels vertically in one plane. Three 209 or 213 panels line up with two 214 panels over 213 mm. The V210 209 opening is 30.85 mm high with 2.5 mm catches to clear the tub.
2. Shift every other column forward by one sheet thickness, as in the [mixed layout](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_staggered_6_mm_face_v210/mixed.png). Align the overlapping square holes. All three sizes join directly in the same orientation.
3. Fill the missing layer at each outside hole with a spacer, or bridge a seam with a two-seat strip. Longer strips span 4, 6, 7 or 10 seats. On a 256 mm bed, print the seven-seat strip upright in the bed plane and the ten-seat strip diagonally. Turn the strip over for the opposite edge so its spine stays outside.
4. Fit the beams and plugs. Start with the nominal 2.6 mm stem in the centre of the fit set. The other stems run from 2.1 to 3.1 mm in 0.1 mm steps around nominal. All share the 13.4 mm cover.

For stacked prints set `copies` in `3dpr_layered.scad`, leave `layer_gap = 0` and run `make_layered.bat` in the part folder. Open `3dpr_layered.3mf` as a project in Bambu Studio. Confirm that filament 2 maps to teal PLA and 4 to black PETG on the AMS. Each sheet uses one material, starting with PLA. Use `working.3mf` for functional plugs because the alternating bands cut through their stems.

## Local laser planner

Run this from the checkout containing action_make_all.py with the [build dependencies](BUILD.md) installed.

```powershell
python -m flask --app webserver.app run --host 127.0.0.1 --port 5703
```

Open the [local planner](http://127.0.0.1:5703/planner/). The existing drawer catalogue remains at /drawers. The planner accepts saves on localhost. It makes individual local files and does not commit or push them.

## Design a laser face

Choose one bin size and enter the exact width and height of the laser-cut face in millimetres. Square faces use the width for both dimensions. The plywood and corner grips add to the overall size shown in **Assembly**. Choose **Fill max** to fit the largest complete grid, or enter the column and row counts. Editing the face size keeps those counts and redistributes the openings. An oversized grid shows its minimum required face size. The count and capacity include both faces.

**Assembly** and **Wrap** show the beam brackets in blue and the L corners in black. Yellow marks the M3 beam screws and white circles mark M6 fixings. Hover over a fixing to see its centre in millimetres from the top left of the plywood. **Laser face** shows the stepped openings, catches, square holes and grip reliefs. Zoom and drag to inspect. Use the actual hardware as a drilling template.

- The default square uses four identical lengths. A rectangular spiral uses two pairs. Each board is 12 mm thick and 209 mm deep. The top runs from the left outside edge to the inside of the right board. Continue clockwise.
- The [long L](https://github.com/oomlout/oomlout_oobb_part_organize_shelf_unit_version_5/tree/main/navigation_oobb/oobb/part/organize/shelf/bracket/corner_l/12_mm_stock/m6/long_30_mm_offset/19_mm_depth) has a 4 mm plate and a 15 mm grip, 12.2 mm channels, 1.5 mm walls and 30 mm fixing offsets. Use four at the front and the mirror variant at the rear. The edge screw belongs over the continuous board. Leave a crossing screw path empty.
- Face clearance is 0.5 mm on each side. In Assembly, Wrap and assembly.svg the top and left arrows measure between the outer edges of the corner brackets. The bottom and right arrows show the board cut lengths. An 888 mm square face uses four 901 mm boards, measures 913 mm across the timber and spans 916.2 mm including the brackets. Corner clearance is added around the inner grip. Default corner relief reaches 2.1 mm in and extends 32.1 mm along the timber from its inside corner. The upright beam centres sit 9.6 mm inside the plywood edge. The upright doubles keep their original 32.5, 34.5 or 41.5 mm screw spacing. The M6 fixing sits halfway between the screws on the board midline. Where a pair cannot fit, the planner uses the single plywood joint. The top and bottom seam brackets each span two additional square holes 19.2 mm apart, centred on the board length in the front elevation. Their centres sit 13.6 mm inside the top board and 10.5 mm inside the bottom board. Turn the top support beams clockwise a quarter turn and the bottom supports anticlockwise when viewed from the front. Each plywood fixing uses a straight 6.5 mm M6 clearance and each beam retains its countersunk M3 seat.
- The generator centres the full envelope of the tote openings on both axes. The stepped lip stays 20 mm above its square centre. The nearer edge joint clears the L clamp by at least 0.6 mm. End rows follow the selected double bracket pitch. The middle rows share the remaining height with at least 1.8 mm between openings. The spacing panel lists end gaps first and middle gaps second when they differ.
- Multiple columns fill the width between the edge seats. Select a [shared beam](README.md#joiner-beams) by the gap between the widest parts of adjacent openings. The calculator shows the quantity for both faces together and links to the matching STL. Gaps from 3 through 15 mm use the nearest whole size, with half millimetres rounded up. For example, an 8.75 mm gap takes the 9 mm beam. The face pitch and square locations retain their exact dimensions. The saved design includes that same part as wide_snap_beam.stl. Above 15 mm each lip has a separate standard runner. A single column stays centred and uses wider screw rails or separate edge supports when needed.
- The read-only spacing panel shows the calculated margins, column and row gaps and fixing insets. All six Systempak bins are 86 mm across. Models 209 to 213 are 109 mm front to back and 29, 29, 35, 40 and 52 mm high respectively. The 550 ml Systempak 214 is 108 mm front to back and 95 mm high. The laser design uses these catalogue envelopes with the stepped lip, tabs and 203 mm beam span. The catalogue does not establish each bin's exact taper, tab or lid clearance. Try one bay before a full sheet.
- Use the beams and caps supplied in the saved laser design in the quantities listed in printing.txt. Use snap_beam.stl, screw_beam.stl and front_plug_square_laser_3mm.stl. Print the bracket files listed in each design's printing.txt. The beam brackets replace the outside screw adapters. Check the upright pitch in printing.txt before reusing a double bracket. Choose and test M6 anchors for the actual stock.

Enter a name and choose **Save & build files**. The name becomes the sixth taxonomy field. Changed designs require a new name. Select a saved design to reopen or rebuild it.

The config/<full OOMP ID>/working.yaml file stores the inputs and resolved plan. Population rechecks folder names and derived dimensions. OOMP materialises a record in parts_source and parts. Each folder includes a front elevation in assembly.svg, a self-contained assembly.scad with both faces, an assembly.json parts list, individual bracket files and the board cuts and fixing locations in printing.txt. Cut face.dxf twice from 3 mm sheet. Align holes in the same through-view. The SVG is an alternative cut path. Apply kerf compensation once in CAM.

Run `python action_make_all.py --part laser-arrays` to rebuild only the saved V210 designs. Earlier saved designs are in [history](history/v9_v10/config).
