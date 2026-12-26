$fn = 50;

difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						translate(v = [0, 0, 0]) {
							rotate(a = [0, 0, 0]) {
								difference() {
									union() {
										translate(v = [0, 1.5, 0]) {
											hull() {
												translate(v = [-4.15, 4.15, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [4.15, 4.15, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-4.15, -4.15, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [4.15, -4.15, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
											}
										}
									}
									union() {
										translate(v = [0, 0, 2.0]) {
											hull() {
												translate(v = [-3.9000000000000004, 2.5, 0]) {
													cylinder(h = 2.65, r = 0.3);
												}
												translate(v = [3.9000000000000004, 2.5, 0]) {
													cylinder(h = 2.65, r = 0.3);
												}
												translate(v = [-3.9000000000000004, -2.5, 0]) {
													cylinder(h = 2.65, r = 0.3);
												}
												translate(v = [3.9000000000000004, -2.5, 0]) {
													cylinder(h = 2.65, r = 0.3);
												}
											}
										}
									}
								}
							}
						}
						translate(v = [0, 0, 0]) {
							rotate(a = [0, 0, 0]) {
								difference() {
									union() {
										translate(v = [-1.425, -1.9, 1.95]) {
											cube(size = [2.85, 3.8, 9.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.325, 1.85], [-1.325, 7.6], [-0.4, 11.6], [-0.4, 11.799999999999999], [-1.625, 11.799999999999999], [-1.625, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.325, 1.85], [1.325, 7.6], [0.4, 11.6], [0.4, 11.799999999999999], [1.625, 11.799999999999999], [1.625, 1.85]]);
												}
											}
										}
									}
								}
							}
						}
					}
					union();
				}
			}
		}
	}
	union();
}
