# Flat cover plug, 2.3 mm stem (3 mm face)

[STL](3dpr.stl) · [Bambu Studio](working.3mf) · [OpenSCAD](3dpr.scad) · [Adjustable stack](3dpr_layered.scad) · [Rebuild stack](make_layered.bat) · [Stack STL](3dpr_layered.stl) · [Two-material project](3dpr_layered.3mf)

Print the 13.4 mm flat cover against the bed. Use the 3 mm face version with a 203 mm beam. Keep the wide rim away from the opening.

The stem is 2.3 mm wide. The hook pocket and insertion depth stay fixed.

Fit trial only. A loose stem can leave the arms unlocked. A tight stem can bind. Check it on a spare beam first.

Edit copies in 3dpr_layered.scad (default 5) and keep layer_gap at zero. Run make_layered.bat in the checkout to rebuild 3dpr_layered.stl and 3dpr_layered.3mf. The stack starts with teal PLA on filament 2, then alternates with black PETG on filament 4 every 1.5 mm. Confirm the AMS tray mapping when sending. Use working.3mf for one level.

Use working.3mf for functional plugs. The stacked project is experimental. Its fixed-height changes run through each plug and can let the stems separate. It enables supports under the projecting covers.

[Checks](validation.json)
