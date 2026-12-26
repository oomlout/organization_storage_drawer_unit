include <cabinet_geometry.scad>
include <beam_joint_geometry.scad>
module part_cap() { cap_panel();
}
module part_side() { side_panel();
}
module part_floor_strip() { cube([15,2,209.0]);
}
module part_dowel() { dowel();
}
module part_wood_30() { wood_screw(30);
}
module part_wood_16() { wood_screw(16);
}
module part_plywood_corner_top_22p6_left() { mirror([1,0,0]) beam_joint([[0, 0]],[-0.9, -34.6, 21.6, 3.9],[15.600000000000001, -28.6],[[4.6, -17.0, -17.0, 2.05]]);
}
module part_plywood_corner_top_22p6_right() { beam_joint([[0, 0]],[-0.9, -34.6, 21.6, 3.9],[15.600000000000001, -28.6],[[4.6, -17.0, -17.0, 2.05]]);
}
module part_plywood_double() { beam_joint([[0, 0], [0, 34.5]],[-0.9, -3.9, 21.6, 38.4],[15.6, 17.25],[[4.6, 5.5, 5.5, 2.05], [4.6, 17.0, 17.5, 2.05], [4.6, 29.0, 29.0, 2.05]]);
}
module part_plywood_seam_top_22p6() { beam_joint([[0, 0], [19.2, 0]],[-0.9, -34.6, 20.099999999999998, 3.9],[9.6, -28.6],[[4.6, -17.0, -17.0, 2.05], [14.6, -17.0, -17.0, 2.05]]);
}
module part_tee4() { beam_joint([[0, 0], [0, 34.5], [19.2, 0], [19.2, 34.5]],[-0.9, -3.9, 20.099999999999998, 38.4],[],[[4.6, 5.5, 5.5, 2.05], [4.6, 17.0, 17.5, 2.05], [4.6, 29.0, 29.0, 2.05], [14.6, 5.5, 5.5, 2.05], [14.6, 17.0, 17.5, 2.05], [14.6, 29.0, 29.0, 2.05]]);
}
module part_plywood_corner_bottom_10p5_left() { mirror([1,0,0]) beam_joint([[0, 0]],[-0.9, -3.9, 21.6, 22.5],[15.600000000000001, 16.5],[[4.6, 5.5, 5.5, 2.05]]);
}
module part_plywood_corner_bottom_10p5_right() { beam_joint([[0, 0]],[-0.9, -3.9, 21.6, 22.5],[15.600000000000001, 16.5],[[4.6, 5.5, 5.5, 2.05]]);
}
module part_plywood_seam_bottom_10p5() { beam_joint([[0, 0], [19.2, 0]],[-0.9, -3.9, 20.099999999999998, 22.5],[9.6, 16.5],[[4.6, 5.5, 5.5, 2.05], [14.6, 5.5, 5.5, 2.05]]);
}
module part_array_unit() { include <array_unit.scad>
}
module part_beam_nut() { include <beam_nut.scad>
}
module part_beam_screw() { include <beam_screw.scad>
}
