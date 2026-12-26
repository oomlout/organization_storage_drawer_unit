copies = 5;
// Leave at zero. Material changes follow absolute Z height.
layer_gap = 0;
use <edge_10.scad>
part_height = 3;
assert(copies >= 1 && floor(copies) == copies && layer_gap >= 0);
for (i = [0 : copies - 1])
    translate([0, 0, i * (part_height + layer_gap)]) v210_item();
