$fn = 50;

difference() {
	union() {
		hull() {
			translate(v = [-51.5, 9.0, 0]) {
				cylinder(h = 3.0, r = 1);
			}
			translate(v = [51.5, 9.0, 0]) {
				cylinder(h = 3.0, r = 1);
			}
			translate(v = [-51.5, -9.0, 0]) {
				cylinder(h = 3.0, r = 1);
			}
			translate(v = [51.5, -9.0, 0]) {
				cylinder(h = 3.0, r = 1);
			}
		}
	}
	union() {
		translate(v = [-47.6, 0.7333333333333334, -0.1]) {
			cube(size = [5.2, 5.2, 3.2]);
		}
		translate(v = [-45.0, -5.0, 2.7]) {
			linear_extrude(height = 0.4) {
				text(font = "Arial:style=Bold", halign = "center", size = 3.0, text = "5.20", valign = "center");
			}
		}
		translate(v = [-32.65, 0.6833333333333336, -0.1]) {
			cube(size = [5.3, 5.3, 3.2]);
		}
		translate(v = [-30.0, -5.0, 2.7]) {
			linear_extrude(height = 0.4) {
				text(font = "Arial:style=Bold", halign = "center", size = 3.0, text = "5.30", valign = "center");
			}
		}
		translate(v = [-17.7, 0.6333333333333333, -0.1]) {
			cube(size = [5.4, 5.4, 3.2]);
		}
		translate(v = [-15.0, -5.0, 2.7]) {
			linear_extrude(height = 0.4) {
				text(font = "Arial:style=Bold", halign = "center", size = 3.0, text = "5.40", valign = "center");
			}
		}
		translate(v = [-2.75, 0.5833333333333335, -0.1]) {
			cube(size = [5.5, 5.5, 3.2]);
		}
		translate(v = [0.0, -5.0, 2.7]) {
			linear_extrude(height = 0.4) {
				text(font = "Arial:style=Bold", halign = "center", size = 3.0, text = "5.50", valign = "center");
			}
		}
		translate(v = [12.2, 0.5333333333333337, -0.1]) {
			cube(size = [5.6, 5.6, 3.2]);
		}
		translate(v = [15.0, -5.0, 2.7]) {
			linear_extrude(height = 0.4) {
				text(font = "Arial:style=Bold", halign = "center", size = 3.0, text = "5.60", valign = "center");
			}
		}
		translate(v = [27.15, 0.4833333333333334, -0.1]) {
			cube(size = [5.7, 5.7, 3.2]);
		}
		translate(v = [30.0, -5.0, 2.7]) {
			linear_extrude(height = 0.4) {
				text(font = "Arial:style=Bold", halign = "center", size = 3.0, text = "5.70", valign = "center");
			}
		}
		translate(v = [42.1, 0.43333333333333357, -0.1]) {
			cube(size = [5.8, 5.8, 3.2]);
		}
		translate(v = [45.0, -5.0, 2.7]) {
			linear_extrude(height = 0.4) {
				text(font = "Arial:style=Bold", halign = "center", size = 3.0, text = "5.80", valign = "center");
			}
		}
	}
}
