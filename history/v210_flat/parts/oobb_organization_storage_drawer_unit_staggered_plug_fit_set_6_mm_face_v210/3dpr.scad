// Millimetres. One print.
module v210_item() {
translate([-90,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.1500000000000001, -1.9, 1.95]) {
											cube(size = [2.3000000000000003, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.05, 1.85], [-1.05, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.35, 14.799999999999999], [-1.35, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.05, 1.85], [1.05, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.35, 14.799999999999999], [1.35, 1.85]]);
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

}
translate([-72,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.2000000000000002, -1.9, 1.95]) {
											cube(size = [2.4000000000000004, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.1, 1.85], [-1.1, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.4000000000000001, 14.799999999999999], [-1.4000000000000001, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.1, 1.85], [1.1, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.4000000000000001, 14.799999999999999], [1.4000000000000001, 1.85]]);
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

}
translate([-54,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.25, -1.9, 1.95]) {
											cube(size = [2.5, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.15, 1.85], [-1.15, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.45, 14.799999999999999], [-1.45, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.15, 1.85], [1.15, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.45, 14.799999999999999], [1.45, 1.85]]);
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

}
translate([-36,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.3, -1.9, 1.95]) {
											cube(size = [2.6, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.2, 1.85], [-1.2, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.5, 14.799999999999999], [-1.5, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.2, 1.85], [1.2, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.5, 14.799999999999999], [1.5, 1.85]]);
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

}
translate([-18,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.35, -1.9, 1.95]) {
											cube(size = [2.7, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.25, 1.85], [-1.25, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.55, 14.799999999999999], [-1.55, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.25, 1.85], [1.25, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.55, 14.799999999999999], [1.55, 1.85]]);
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

}
translate([0,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.4000000000000001, -1.9, 1.95]) {
											cube(size = [2.8000000000000003, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.3, 1.85], [-1.3, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.6, 14.799999999999999], [-1.6, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.3, 1.85], [1.3, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.6, 14.799999999999999], [1.6, 1.85]]);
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

}
translate([18,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.4500000000000002, -1.9, 1.95]) {
											cube(size = [2.9000000000000004, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.35, 1.85], [-1.35, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.6500000000000001, 14.799999999999999], [-1.6500000000000001, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.35, 1.85], [1.35, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.6500000000000001, 14.799999999999999], [1.6500000000000001, 1.85]]);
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

}
translate([36,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.5, -1.9, 1.95]) {
											cube(size = [3.0, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.4, 1.85], [-1.4, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.7, 14.799999999999999], [-1.7, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.4, 1.85], [1.4, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.7, 14.799999999999999], [1.7, 1.85]]);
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

}
translate([54,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.55, -1.9, 1.95]) {
											cube(size = [3.1, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.45, 1.85], [-1.45, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.75, 14.799999999999999], [-1.75, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.45, 1.85], [1.45, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.75, 14.799999999999999], [1.75, 1.85]]);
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

}
translate([72,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.6, -1.9, 1.95]) {
											cube(size = [3.2, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.5, 1.85], [-1.5, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.8, 14.799999999999999], [-1.8, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.5, 1.85], [1.5, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.8, 14.799999999999999], [1.8, 1.85]]);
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

}
translate([90,0,0]) {
$fn = 64;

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
												translate(v = [-5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, 5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [-5.95, -5.95, 0]) {
													cylinder(h = 4.55, r = 0.75);
												}
												translate(v = [5.95, -5.95, 0]) {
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
										translate(v = [-1.6500000000000001, -1.9, 1.95]) {
											cube(size = [3.3000000000000003, 3.8, 12.65]);
										}
									}
									union() {
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[-1.55, 1.85], [-1.55, 10.6], [-0.4, 14.6], [-0.4, 14.799999999999999], [-1.85, 14.799999999999999], [-1.85, 1.85]]);
												}
											}
										}
										translate(v = [0, 2.0, 0]) {
											rotate(a = [90, 0, 0]) {
												linear_extrude(height = 4.0) {
													polygon(points = [[1.55, 1.85], [1.55, 10.6], [0.4, 14.6], [0.4, 14.799999999999999], [1.85, 14.799999999999999], [1.85, 1.85]]);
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

}
}
v210_item();
