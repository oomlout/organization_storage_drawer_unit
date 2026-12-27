# Flat cover plug, 2.5 mm stem (6 mm face)

[STL](../../../../parts/oobb_organization_storage_drawer_unit_staggered_plug_6_mm_face_minus_0_1_mm_2_5_mm_stem_v210/3dpr.stl) · [Bambu Studio](../../../../parts/oobb_organization_storage_drawer_unit_staggered_plug_6_mm_face_minus_0_1_mm_2_5_mm_stem_v210/working.3mf) · [OpenSCAD](3dpr.scad) · [Adjustable stack](3dpr_layered.scad) · [Rebuild stack](make_layered.bat) · [Stack STL](../../../../parts/oobb_organization_storage_drawer_unit_staggered_plug_6_mm_face_minus_0_1_mm_2_5_mm_stem_v210/3dpr_layered.stl) · [Two-material project](../../../../parts/oobb_organization_storage_drawer_unit_staggered_plug_6_mm_face_minus_0_1_mm_2_5_mm_stem_v210/3dpr_layered.3mf)

Print the 13.4 mm flat cover against the bed. Use the 6 mm face version with a 197 mm beam. Keep the wide rim away from the opening.

The stem is 2.5 mm wide. The hook pocket and insertion depth stay fixed.

Fit trial only. A loose stem can leave the arms unlocked. A tight stem can bind. Check it on a spare beam first.

Edit copies in 3dpr_layered.scad (default 5) and keep layer_gap at zero. Run make_layered.bat in the checkout to rebuild 3dpr_layered.stl and 3dpr_layered.3mf. The stack starts with teal PLA on filament 2, then alternates with black PETG on filament 4 every 3 mm. Confirm the AMS tray mapping when sending. Use working.3mf for one level.

Use working.3mf for functional plugs. The stacked project is experimental. Its fixed-height changes run through each plug and can let the stems separate. It enables supports under the projecting covers.

[Checks](validation.json)
