$fn=48;
multmatrix([[1,0,0,0],[0,0,1,0],[0,1,0,0]]) difference() {
cube([593.0,209.0,12]);
translate([36.0, 16, -1]) cylinder(d=10,h=14);
translate([36.0, 193.0, -1]) cylinder(d=10,h=14);
translate([36.0,-1,6.0]) rotate([-90,0,0]) cylinder(d=6.6,h=24);
translate([36.0,210.0,6.0]) rotate([90,0,0]) cylinder(d=6.6,h=24);
translate([557.0, 16, -1]) cylinder(d=10,h=14);
translate([557.0, 193.0, -1]) cylinder(d=10,h=14);
translate([557.0,-1,6.0]) rotate([-90,0,0]) cylinder(d=6.6,h=24);
translate([557.0,210.0,6.0]) rotate([90,0,0]) cylinder(d=6.6,h=24);
}
