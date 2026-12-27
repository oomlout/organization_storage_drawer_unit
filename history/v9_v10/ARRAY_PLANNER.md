# Drawer array experiments

Run this from the checkout containing action_make_all.py with the [build dependencies](BUILD.md) installed.

```powershell
python -m flask --app webserver.app run --host 127.0.0.1 --port 5703
```

Open the [local planner](http://127.0.0.1:5703/planner/). The existing drawer catalogue remains at /drawers. The planner accepts saves on localhost. It makes individual local files and does not commit or push them.

## Design a laser face

Choose one bin size and enter the exact width and height of the laser-cut face in millimetres. Square faces use the width for both dimensions. The plywood and corner grips add to the overall size shown in **Assembly**. Choose **Fill max** to fit the largest complete grid, or enter the column and row counts. Editing the face size keeps those counts and redistributes the openings. An oversized grid shows its minimum required face size. The count and capacity include both faces.

**Assembly** and **Wrap** show the V9 beam brackets in blue and the L corners in black. Yellow marks the M3 beam screws and white circles mark M6 fixings. Hover over a fixing to see its centre in millimetres from the top left of the plywood. **Laser face** shows the stepped openings, catches, square holes and grip reliefs. Zoom and drag to inspect. Use the actual hardware as a drilling template.

- The default square uses four identical lengths. A rectangular spiral uses two pairs. Each board is 12 mm thick and 209 mm deep. The top runs from the left outside edge to the inside of the right board. Continue clockwise.
- The [long L](https://github.com/oomlout/oomlout_oobb_part_organize_shelf_unit_version_5/tree/main/navigation_oobb/oobb/part/organize/shelf/bracket/corner_l/12_mm_stock/m6/long_30_mm_offset/19_mm_depth) has a 4 mm plate and a 15 mm grip, 12.2 mm channels, 1.5 mm walls and 30 mm fixing offsets. Use four at the front and the mirror variant at the rear. The edge screw belongs over the continuous board. Leave a crossing screw path empty.
- Face clearance is 0.5 mm on each side. In Assembly, Wrap and assembly.svg the top and left arrows measure between the outer edges of the corner brackets. The bottom and right arrows show the board cut lengths. An 888 mm square face uses four 901 mm boards, measures 913 mm across the timber and spans 916.2 mm including the brackets. Corner clearance is added around the inner grip. Default corner relief reaches 2.1 mm in and extends 32.1 mm along the timber from its inside corner. The upright beam centres sit 9.6 mm inside the plywood edge. The upright V9 doubles keep their original 32.5, 34.5 or 41.5 mm screw spacing. The M6 fixing sits halfway between the screws on the board midline. Where a pair cannot fit, the planner uses the single V9 plywood joint. The top and bottom V9 seam brackets each span two additional square holes 19.2 mm apart, centred on the board length in the front elevation. Their centres sit 13.6 mm inside the top board and 10.5 mm inside the bottom board. Turn the top support beams clockwise a quarter turn and the bottom supports anticlockwise when viewed from the front. Each plywood fixing uses a straight 6.5 mm M6 clearance and each beam retains its V9 countersunk M3 seat. The legacy cabinets still use their wood screws.
- The generator centres the full envelope of the tote openings on both axes. The stepped lip stays 20 mm above its square centre. The nearer edge joint clears the L clamp by at least 0.6 mm. End rows follow the selected double bracket pitch. The middle rows share the remaining height with at least 1.8 mm between openings. The spacing panel lists end gaps first and middle gaps second when they differ.
- Multiple columns fill the width between the V9 edge seats. Select a [shared beam](README.md#shared-joiner-beams) by the gap between the widest parts of adjacent openings. The calculator shows the quantity for both faces together and links to the matching STL. Gaps from 3 through 15 mm use the nearest whole size, with half millimetres rounded up. For example, an 8.75 mm gap takes the 9 mm beam. The face pitch and square locations retain their exact dimensions. The saved design includes that same part as wide_snap_beam.stl. Above 15 mm each lip has a separate standard runner. A single column stays centred and uses wider screw rails or separate edge supports when needed.
- The read-only spacing panel shows the calculated margins, column and row gaps and fixing insets. All six Systempak bins are 86 mm across. Models 209 to 213 are 109 mm front to back and 29, 29, 35, 40 and 52 mm high respectively. The 550 ml Systempak 214 is 108 mm front to back and 95 mm high. The laser design uses these catalogue envelopes with the V9 stepped lip, tabs and 203 mm beam span. The catalogue does not establish each bin's exact taper, tab or lid clearance. Try one bay before a full sheet.
- Use the [V9 beams and caps](parts/oobb_organization_storage_drawer_unit_systempak_209_100_ml_2_column_7_row_v9/) in the quantities listed in printing.txt. Use snap_beam.stl, screw_beam.stl and front_plug_square_laser_3mm.stl. Print the bracket files listed in each design's printing.txt. The beam brackets replace the outside screw adapters. Check the upright pitch in printing.txt before reusing a double bracket. Choose and test M6 anchors for the actual stock.

Enter a name and choose **Save & build files**. The name becomes the sixth taxonomy field. For example, Bench 3 by 7 becomes [this configuration](config/oobb_organization_storage_drawer_unit_laser_array_bench_3_by_7_v9/working.yaml). Changed designs require a new name. Select a saved design to reopen or rebuild it.

The config/<full OOMP ID>/working.yaml file stores the inputs and resolved plan. Population rechecks folder names and derived dimensions. OOMP materialises a record in parts_source and parts. Each folder includes a front elevation in assembly.svg, a self-contained assembly.scad with both faces, an assembly.json parts list, individual bracket files and the board cuts and fixing locations in printing.txt. Cut face.dxf twice from 3 mm sheet. Align holes in the same through-view. The SVG is an alternative cut path. Apply kerf compensation once in CAM. The two samples are [Bench 3 by 7](parts/oobb_organization_storage_drawer_unit_laser_array_bench_3_by_7_v9/) and [Tall bins 300](parts/oobb_organization_storage_drawer_unit_laser_array_tall_bins_300_v9/).

## Rebuild

```powershell
python action_make_all.py --part laser-arrays
python action_make_all.py --part laser-bench_3_by_7
python action_make_all.py --part joiner-beams
python action_make_all.py --part tile-214
python action_make_all.py --part tile-214-6mm
python action_make_all.py --part tile-214-transition
python action_make_all.py --part tile-214-transition-6mm
python -m unittest discover -s tests
python action_check_array_fit.py
```

The normal make-all includes both experiments. The optional mesh check uses the adjacent shelf repo and built 2x7 beams. To refresh drawer_series.yaml from sibling catalogues run `python action_ingest_drawer_series.py` with optional --packaging and --shelf repository paths. The portable snapshot allows generation without those checkouts. Check saved design dimensions after changing a source profile.

## Printed interior tiles

### V10 staggered panels

Choose a [V10 print set](README.md#v10-staggered-panels) by the thickness at the beam hole. Both use a **5 mm gap** beam with an 11.2 mm runner. A 3 mm face uses two 1.5 mm sheets and a [203 mm beam](../../parts/oobb_organization_storage_drawer_unit_joiner_beam_3_mm_face_5_mm_gap_v210/3dpr.stl). A 6 mm face uses two 3 mm sheets and a [197 mm beam](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_staggered_6_mm_face_v10/joiner_beam_6mm_face.stl). Rebuild both sets with `python action_make_all.py --part v10`.

The 92.5 mm pitch leaves 6.5 mm between centred pot lips. Each side of the 87.5 mm opening has 2.4 mm of printed material beside the lip, with a 0.2 mm seam. Keep earlier 90.5 mm panels in their own array.

1. Keep the keys at the top of every panel. Join panels vertically in one plane. Three 209 or 213 panels line up with two 214 panels over 213 mm. The V10 209 opening is 30.85 mm high with 2.5 mm catches to clear the tub.
2. Shift every other column forward by one sheet thickness, as in the [mixed layout](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_staggered_6_mm_face_v10/mixed.png). Align the overlapping square holes. All three sizes join directly in the same orientation.
3. Fill the missing layer at each outside hole with a spacer, or bridge a seam with a two-seat strip. Longer strips span 4, 6, 7 or 10 seats. On a 256 mm bed, print the seven-seat strip upright in the bed plane and the ten-seat strip diagonally. Turn the strip over for the opposite edge so its spine stays outside.
4. Fit the beams and plugs. Start with the nominal 2.6 mm stem in the centre of the fit set. The other stems run from 2.1 to 3.1 mm in 0.1 mm steps around nominal. All share the 13.4 mm cover.

For stacked prints set `copies` in `3dpr_layered.scad`, leave `layer_gap = 0` and run `make_layered.bat` in the part folder. Open `3dpr_layered.3mf` as a project in Bambu Studio. Confirm that filament 2 maps to teal PLA and 4 to black PETG on the AMS. Each sheet uses one material, starting with PLA. Use `working.3mf` for functional plugs because the alternating bands cut through their stems.

### V9 mirrored tiles and 214 transitions

| Neighbouring drawers | 3 mm face | 6 mm face |
| --- | --- | --- |
| Only 214s, one drawer per frame | [Regular A/B](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_single_drawer_face_v9/README.md) | [Regular A/B](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_single_drawer_face_6_mm_v9/README.md) |
| 209 or 213 on the left, regular 214 on the right | [Transition](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_transition_face_v9/README.md) | [Transition](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_transition_face_6_mm_v9/README.md) |
| 71 mm grid on both sides | [Original three-piece set](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_modular_face_v9/README.md) | [Original three-piece set](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_modular_face_6_mm_v9/README.md) |

For a 214-only build, print **3dpr.stl** in the regular folder. It contains one A and one B, each a complete frame on a 106.5 mm pitch. Alternate hands across and down. To build this pair alone, use the selector `tile-214-only` or `tile-214-only-6mm`.

Use one transition column to start a run of regular 214s beside the smaller drawers. In the [mixed example](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_transition_face_v9/example_mixed.png) the left edge meets three 71 mm tiles, and the right edge meets two 106.5 mm tiles. Print the main set without supports. For [taller stacks](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_transition_face_v9/example_stacked.png), every second 213 mm block uses the alternate top and middle in **working_alt.3mf** with supports under their raised tabs. The base is unchanged.

### Original 71 mm grid

Choose the face thickness to match the beam span. For a 6 mm face use the [209](parts/oobb_organization_storage_drawer_unit_systempak_209_100_ml_modular_face_6_mm_v9/), [213](parts/oobb_organization_storage_drawer_unit_systempak_213_300_ml_modular_face_6_mm_v9/) or [214](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_modular_face_6_mm_v9/) thick tiles. Each joint stacks two 3 mm tabs. The original 197 mm beams fit directly. Each folder also contains a wider replacement beam and its matching cap. The 3 mm face versions below use 203 mm beams. Keep the face thickness consistent throughout a build.

Each **3dpr.stl** includes every regular and mirrored piece for that size. Individual STLs are available alongside it. The [209 pair](parts/oobb_organization_storage_drawer_unit_systempak_209_100_ml_modular_face_v9/README.md) and [213 pair](parts/oobb_organization_storage_drawer_unit_systempak_213_300_ml_modular_face_v9/README.md) use the same 90.5 × 71 mm repeat. One 213 occupies two 209 rows. The [214 set](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_modular_face_v9/README.md) includes A and B for the top, middle and base. Each 214 spans three rows, so a three-piece column holds two drawers.

Print flat with supports off. Turn A over left to right and leave B flat. Lay A over B, alternating across and down with the long tongues at the top left. The [mixed face](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_modular_face_v9/example_mixed.png) holds six 209s, three 213s and two 214s. Print [one mixed set](parts/oobb_organization_storage_drawer_unit_systempak_214_550_ml_modular_face_v9/working_mixed.3mf) per face. Fit 12 [3 mm gap joiner beams](../../parts/oobb_organization_storage_drawer_unit_joiner_beam_3_mm_face_3_mm_gap_v210_default/3dpr.stl) through the paired 1.5 mm tabs and use two standard printed-face caps per beam. Leave the perimeter seats open in these interior trials. Check the fit of one open tub before printing a full bank.
