# Workshop 214 · Systempak 214

[Offline assembly guide (HTML)](assembly.html) · [Full assembly guide (PDF)](assembly.pdf) · [Cut sheet (PDF)](cut-sheet.pdf) · [Cut list (PDF)](cut-list.pdf) · [Cut list (CSV)](cuts.csv) · [Print list (PDF)](print-list.pdf)

Download the HTML file and open it locally. Choose **Full PDF** to save all 12 pages, or **Workshop files** for the cut sheets, patterns and lists. Everything in the viewer works offline.

The guide includes the plywood cut list on page 4, the drilling map on page 5 and corner joints on page 6.

6 × 6 open drawers per face. 72 pots across both sides. The 12 mm plywood wrap measures 593 × 668 × 209 mm before fittings.

![Assembled cabinet](studio.jpg)

The top and bottom run the full width. Fit the sides between them. Trim both tabs flush on the 12 top-row panels across both faces. Leave all lower tabs intact. [Trimmed reference](cad/installed_top.stl)

[Contact sheet](contact-sheet.jpg) · [Booklet preview](booklet-pages.jpg) · [Step-by-step text](assembly-instructions.md)

[DXF](cuts.dxf) · [Cut map](cuts.svg) · [Drill positions](drilling.csv)

[Assembly](assembly.scad) · [Blender scene](assembly.blend) · [Elevation](assembly.svg) · [All placements](assembly.json) · [Fit checks](validation.json)

## Print schedule

Open the 3MF as a project. Check that slot 2 is teal PLA and 4 is black PETG. Slots 1 and 3 carry black and yellow hardware. Keep the relaxed snap beam for printing.

| Plate | Pieces | Runs | Total | Slot |
| --- | ---: | ---: | ---: | --- |
| [corner_l_x4.3mf](print/corner_l_x4.3mf) | 4 | 1 | 4 | 3 |
| [corner_l_mirror_x4.3mf](print/corner_l_mirror_x4.3mf) | 4 | 1 | 4 | 3 |
| [edge_10_x4.3mf](print/edge_10_x4.3mf) | 4 | 1 | 4 | 2 / 4 |
| [edge_2_x4.3mf](print/edge_2_x4.3mf) | 4 | 1 | 4 | 2 / 4 |
| [edge_6_x4.3mf](print/edge_6_x4.3mf) | 4 | 1 | 4 | 2 / 4 |
| [mount_bottom_x10.3mf](print/mount_bottom_x10.3mf) | 10 | 1 | 10 | 3 |
| [mount_side_x12.3mf](print/mount_side_x12.3mf) | 12 | 2 | 24 | 3 |
| [mount_top_x5.3mf](print/mount_top_x5.3mf) | 5 | 1 | 5 | 3 |
| [mount_top_rear_x5.3mf](print/mount_top_rear_x5.3mf) | 5 | 1 | 5 | 3 |
| [panel_x5.3mf](print/panel_x5.3mf) | 5 | 14 | 70 | 2 / 4 |
| [panel_x2.3mf](print/panel_x2.3mf) | 2 | 1 | 2 | 2 / 4 |
| [plug_x52.3mf](print/plug_x52.3mf) | 52 | 4 | 208 | 1 |
| [screw_beam_x9.3mf](print/screw_beam_x9.3mf) | 9 | 2 | 18 | 1 |
| [screw_beam_x4.3mf](print/screw_beam_x4.3mf) | 4 | 1 | 4 | 1 |
| [snap_beam_x8.3mf](print/snap_beam_x8.3mf) | 8 | 13 | 104 | 1 |

## Loose parts

| Model | Qty | Files |
| --- | ---: | --- |
| panel | 72 | [STL](cad/panel.stl) · [SCAD](cad/panel.scad) · [Stack](cad/panel_layered.scad) |
| corner l | 4 | [STL](cad/corner_l.stl) · [SCAD](cad/corner_l.scad) |
| corner l mirror | 4 | [STL](cad/corner_l_mirror.stl) · [SCAD](cad/corner_l_mirror.scad) |
| screw beam | 22 | [STL](cad/screw_beam.stl) · [SCAD](cad/screw_beam.scad) |
| snap beam | 104 | [STL](cad/snap_beam.stl) · [SCAD](cad/snap_beam.scad) |
| plug | 208 | [STL](cad/plug.stl) · [SCAD](cad/plug.scad) |
| edge 10 | 4 | [STL](cad/edge_10.stl) · [SCAD](cad/edge_10.scad) · [Stack](cad/edge_10_layered.scad) |
| edge 6 | 4 | [STL](cad/edge_6.stl) · [SCAD](cad/edge_6.scad) · [Stack](cad/edge_6_layered.scad) |
| edge 2 | 4 | [STL](cad/edge_2.stl) · [SCAD](cad/edge_2.scad) · [Stack](cad/edge_2_layered.scad) |
| mount side | 24 | [STL](cad/mount_side.stl) · [SCAD](cad/mount_side.scad) |
| mount top | 5 | [STL](cad/mount_top.stl) · [SCAD](cad/mount_top.scad) |
| mount top rear | 5 | [STL](cad/mount_top_rear.stl) · [SCAD](cad/mount_top_rear.scad) |
| mount bottom | 10 | [STL](cad/mount_bottom.stl) · [SCAD](cad/mount_bottom.scad) |

![Inside the frame](skeleton.jpg)

![Exploded assembly](exploded.jpg)

![Mount detail](detail.jpg)

![Rear bank](reverse.jpg)

AI-assisted design. Print and fit a sample before making a complete set. [Build notes](README_AI.md)
