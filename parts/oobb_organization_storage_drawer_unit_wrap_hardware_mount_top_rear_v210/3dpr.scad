$fn = 50;

difference() {
	union() {
		translate(v = [-5, -5, 0]) {
			cube(size = [11, 10, 6]);
		}
		translate(v = [5, 0.10000000000000009, 0]) {
			cube(size = [21.5, 2.8, 6]);
		}
		translate(v = [25.5, -10, 0]) {
			cube(size = [16.25, 20, 6]);
		}
		translate(v = [37.75, -10, 0]) {
			cube(size = [4, 20, 29]);
		}
		translate(v = [-2.5, -2.5, 5.9]) {
			cube(size = [5, 5, 3.0500000000000003]);
		}
	}
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 180, 0]) {
				difference() {
					union() {
						translate(v = [0, 0, -25.0]) {
							cylinder(h = 25, r = 1.5);
						}
						translate(v = [0, 0, -1.9]) {
							cylinder(h = 1.9, r1 = 1.8, r2 = 3.6);
						}
						cylinder(h = 250, r = 3.6);
						translate(v = [0, 0, -25.0]) {
							cylinder(h = 25, r = 1.8);
						}
						translate(v = [0, 0, -25.0]) {
							cylinder(h = 25, r = 1.5);
						}
					}
					union();
				}
			}
		}
		translate(v = [37.0, 0, 20]) {
			rotate(a = [0, 90, 0]) {
				cylinder(h = 6, r = 2.25);
			}
		}
	}
}
