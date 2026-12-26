$fn=64; tie_t=3.0;
module native_adapter(){
$fn = 50;

difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						translate(v = [-0.35, 0, 0]) {
							hull() {
								translate(v = [-4.4, 4.25, 0]) {
									cylinder(h = 3.0, r = 0.75);
								}
								translate(v = [4.4, 4.25, 0]) {
									cylinder(h = 3.0, r = 0.75);
								}
								translate(v = [-4.4, -4.25, 0]) {
									cylinder(h = 3.0, r = 0.75);
								}
								translate(v = [4.4, -4.25, 0]) {
									cylinder(h = 3.0, r = 0.75);
								}
							}
						}
						translate(v = [-2.5, -2.5, 2.95]) {
							cube(size = [5.0, 5.0, 1.5]);
						}
					}
					union() {
						translate(v = [0, 0, 0]) {
							rotate(a = [0, 180, 0]) {
								difference() {
									union() {
										translate(v = [0, 0, -20.0]) {
											cylinder(h = 20.0, r = 1.5);
										}
										translate(v = [0, 0, -1.9]) {
											cylinder(h = 1.9, r1 = 1.8, r2 = 3.6);
										}
										cylinder(h = 250, r = 3.6);
										translate(v = [0, 0, -20.0]) {
											cylinder(h = 20.0, r = 1.8);
										}
										translate(v = [0, 0, -20.0]) {
											cylinder(h = 20.0, r = 1.5);
										}
									}
									union();
								}
							}
						}
						translate(v = [-1.5, -3.0, 3.0]) {
							cube(size = [3.0, 6.0, 1.55]);
						}
						translate(v = [0, 2.6, 0]) {
							rotate(a = [90, 0, 0]) {
								linear_extrude(height = 5.2) {
									polygon(points = [[-2.7, 3.85], [-1.9, 4.65], [-2.7, 4.65]]);
								}
							}
						}
						translate(v = [0, 2.6, 0]) {
							rotate(a = [90, 0, 0]) {
								linear_extrude(height = 5.2) {
									polygon(points = [[2.7, 3.85], [1.9, 4.65], [2.7, 4.65]]);
								}
							}
						}
						translate(v = [-4.6, -5.5, -0.1]) {
							cylinder(h = 3.2, r = 3.15);
						}
						translate(v = [-4.6, 5.5, -0.1]) {
							cylinder(h = 3.2, r = 3.15);
						}
						translate(v = [4.6, -5.5, -0.1]) {
							cylinder(h = 3.2, r = 3.15);
						}
						translate(v = [4.6, 5.5, -0.1]) {
							cylinder(h = 3.2, r = 3.15);
						}
					}
				}
			}
		}
	}
	union();
}

}
module m6_tool(){
$fn = 50;

difference() {
	union() {
		translate(v = [0, 0, -0.1]) {
			cylinder(h = 3.2, r = 3.25);
		}
	}
	union();
}

}

module joint_bores(holes,wood,access) {
  for(slot=access) hull()
    for(y=[slot[1],slot[2]]) translate([slot[0],y,-.05]) cylinder(r=slot[3],h=tie_t+.1);
  // Leave the OOBB countersink and pilot cheeks of each native adapter intact.
  for(p=holes) translate([p[0],p[1],-.05]) cylinder(d=7,h=tie_t+.1);

  translate(wood) m6_tool();
}

module plate_outline(bounds) {
  r=2;
  offset(r=r) translate([bounds[0]+r,bounds[1]+r])
    square([bounds[2]-bounds[0]-2*r,bounds[3]-bounds[1]-2*r]);
}
module beam_joint(holes,bounds,wood=[],access=[]) {
  union(){
    for(p=holes) translate(p) intersection(){
      native_adapter();
      cylinder(r=4,h=12);
    }
    difference(){
      linear_extrude(tie_t) union(){
        plate_outline(bounds);
        for(p=holes) hull(){
          translate(p) circle(r=4.1);
          translate([p[0]+(p[0]==0 ? 3 : -3),p[1]]) circle(r=4.1);
        }
      }
      joint_bores(holes,wood,access);
    }
  }
}

beam_joint([[0, 0], [19.2, 0]],[-0.9, -25.6, 20.099999999999998, 3.9],[9.6, -19.6]);
