from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml
from drawer_layout import BINS, DEFAULTS, layout, configuration, records
from laser_array import validate_plan, preview
from working_scad import laser_face_profile, tile_shapes
from working_oomp_populate import selected_options, record_id
from printed_module import trial


class PlannerTests(unittest.TestCase):
    def test_catalogue(self):
        self.assertEqual([(k,v["capacity_ml"],v["height"]) for k,v in BINS.items()],
                         [("209",100,29),("210",150,29),("211",200,35),("212",250,40),("213",300,52),("214",550,95)])
        for key,item in BINS.items():
            depth = 108 if key=="214" else 109
            self.assertEqual(item["depth"],depth)
            self.assertIn(f"{depth}_mm_width_86_mm_height", item["container"])
            for c,r in ((1,1),(1,5),(2,2),(4,12)):
                for shape in ("square","rectangle"):
                    p=layout(dict(bin=key,columns=c,rows=r,shape=shape,width=1300,height=1350))
                    report=validate_plan(p,laser_face_profile(p))
                    self.assertEqual(report["contours"],1+c*r+len(p["mounts"]))
                    self.assertEqual(report["corner_clearance_mm"],.5)
                    self.assertEqual(report["edge_joints_per_face"],len(p["plates"]))
                    self.assertEqual(p["count"],2*c*r)
                    self.assertEqual(p["joint_pitch"],15.6)
                    self.assertEqual({m["side"] for m in p["plates"]},{"left","right","top","bottom"})
                    self.assertEqual(report["corners_per_face"],4)
                    screw_holes = {(m["x"],m["y"]) for m in p["mounts"] if m["screw"]}
                    self.assertEqual(screw_holes,{tuple(h) for plate in p["plates"] for h in plate["holes"]})
                    for m in p["plates"]:
                        x,y = m["m6"]
                        if m["side"] in ("left","right"):
                            self.assertAlmostEqual(min(x,p["W"]-x),6)
                            for u,v in m["holes"]:
                                self.assertAlmostEqual(min(u,p["W"]-u),21.6)
                        else:
                            self.assertAlmostEqual(min(y,p["H"]-y),6)
                            self.assertEqual(len(m["holes"]),2)
                            for u,v in m["holes"]:
                                self.assertAlmostEqual(abs(u-x),9.6)
                                self.assertAlmostEqual(abs(v-y),19.6 if m["side"]=="top" else 16.5)
                    if shape=="square":
                        self.assertEqual(len(set(b["length"] for b in p["boards"])),1)

    def test_brackets_in_diagram_and_assembly(self):
        from working_scad import laser_hardware
        from collections import Counter
        from xml.etree.ElementTree import fromstring
        p = layout({})
        expected = Counter(corner_l=4, plywood_double_m6=4, plywood_seam_top_m6=1, plywood_seam_bottom_m6=1)
        g = fromstring("<svg>"+preview(p)["hardware"]+"</svg>")
        self.assertEqual(Counter(e.attrib["data-bracket"] for e in g),expected)
        self.assertEqual(Counter(name for name,_ in laser_hardware(p)),expected)
        expected["corner_l_mirror"] = expected.pop("corner_l")
        self.assertEqual(Counter(name for name,_ in laser_hardware(p,True)),expected)
        self.assertEqual(sum(m["screw"] for m in p["mounts"]),12)
        p["plates"][0]["m6"][1] += 1
        with self.assertRaises(ValueError):
            validate_plan(p,laser_face_profile(p))

    def test_fill_matches_exhaustive_search(self):
        for key in BINS:
            for shape in ("square","rectangle"):
                args=dict(bin=key,shape=shape)
                for w,h in ((300,300),(225,399),(314.3,314.3),(400,367),(500,185),(395,395)):
                    p=layout(dict(args,mode="fill",width=w,height=h))
                    self.assertEqual(p["face"],[w,w if shape=="square" else h])
                    best=0
                    for c in range(1,7):
                        for r in range(1,16):
                            try:
                                candidate=layout(dict(args,columns=c,rows=r,width=w,height=h))
                            except ValueError:
                                continue
                            best=max(best,candidate["count"])
                    self.assertEqual(best,p["count"])

    def test_centring_and_automatic_spacing(self):
        for key in BINS:
            for shape in ("square", "rectangle"):
                for columns, rows in ((1,1), (2,4), (2,5), (3,7), (4,5), (3,12)):
                    with self.subTest(bin=key, shape=shape, grid=(columns,rows)):
                        p = layout(dict(bin=key, columns=columns, rows=rows, shape=shape,width=1300,height=1350))
                        openings = list(laser_face_profile(p).interiors)[:columns*rows]
                        x0,y0,_,_ = openings[0].bounds
                        _,_,x1,y1 = openings[-1].bounds
                        self.assertAlmostEqual(x0+x1,p["W"])
                        self.assertAlmostEqual(y0+y1,p["H"])
                        self.assertAlmostEqual(x0-p["stock"],p["margins"]["side"])
                        self.assertAlmostEqual(y0-p["stock"],p["margins"]["end"])
                        extra = [m for m in p["mounts"] if m["support"]]
                        for m in extra:
                            self.assertTrue(any(abs(m["x"]+n["x"]-p["W"])<.0001
                                                and m["y"]==n["y"] for n in extra))
                        for row in range(rows):
                            start = openings[row*columns].bounds[1]
                            seats=[m for m in p["mounts"] if not m["support"] and abs(m["y"]-start-20)<.0001]
                            self.assertEqual(len(seats),2*columns)
                            if row:
                                self.assertAlmostEqual(p["row_gaps"][row-1],start-openings[(row-1)*columns].bounds[3],places=4)
                                self.assertGreaterEqual(p["row_gaps"][row-1],1.8)
        self.assertEqual(layout({})["face"],[400,400])

    def test_exact_face_and_column_spacing(self):
        from working_scad import laser_bracket_shapes
        from drawer_layout import ROOT
        import json
        joints = json.loads(next((ROOT/"parts").glob("*_plywood_joint_v9/assembly.json")).read_text())["parts"]
        for width,gap in ((288.5,3),(300,8.75),(400,58.75),(405.5,61.5)):
            p = layout(dict(width=width,height=400,shape="rectangle"))
            profile = laser_face_profile(p)
            validate_plan(p,profile)
            self.assertAlmostEqual(profile.bounds[2]-profile.bounds[0],width)
            self.assertEqual(p["face"],[width,400])
            self.assertAlmostEqual(p["column_gap"],gap)
            for i in (0,1):
                self.assertAlmostEqual(profile.interiors[i+1].bounds[0]-profile.interiors[i].bounds[2],gap)
            for m in p["plates"]:
                if m["side"] in ("left","right"):
                    self.assertAlmostEqual(m["holes"][1][1]-m["holes"][0][1],41.5)
                    self.assertAlmostEqual(min(m["holes"][0][0],p["W"]-m["holes"][0][0]),21.6)
            self.assertEqual(list(laser_bracket_shapes(p)["plywood_double_m6"]),joints["plywood_double_41p5"])
            self.assertAlmostEqual(p["runner_extension"],round(gap)-1.8 if gap<=15 else 0)
        with self.assertRaisesRegex(ValueError,"288.5"):
            layout(dict(width=288.499,shape="rectangle"))
        self.assertEqual(layout(dict(width=288.499,mode="fill"))["settings"]["columns"],2)
        self.assertEqual(layout(dict(width=288.5,mode="fill"))["settings"]["columns"],3)

    def test_board_and_bracket_dimensions(self):
        from xml.etree.ElementTree import fromstring
        from laser_array import elevation
        p = layout(dict(width=888))
        self.assertEqual(p["settings"]["clearance"],.5)
        self.assertEqual(p["face"],[888,888])
        self.assertEqual((p["W"],p["H"]),(913,913))
        self.assertEqual(p["outer"],[916.2,916.2])
        self.assertEqual([v["length"] for v in p["boards"]],[901]*4)
        p = layout(dict(width=888,height=400,shape="rectangle"))
        dims = preview(p)["dimensions"]
        drawing = fromstring("<svg>"+dims+"</svg>")
        self.assertEqual([v.text for v in drawing.iter("text")],
                         ["Overall 916.2 mm","Overall 428.2 mm","Board 901 mm","Board 413 mm"])
        self.assertIn(dims,elevation(p,laser_face_profile(p)))
        self.assertTrue(drawing[2].get("transform").startswith("translate(12 "))
        self.assertIn(" 413.0)",drawing[3].get("transform"))

    def test_single_column_uses_both_lips(self):
        for width in (107.5,120,131.9,200):
            p = layout(dict(width=width,columns=1,rows=1))
            x = p["first"][0]
            self.assertAlmostEqual(x,p["W"]/2)
            left,right = [m for m in p["mounts"] if not m["support"]]
            self.assertAlmostEqual(left["x"]+left.get("extension",0),x-44.65)
            self.assertAlmostEqual(right["x"]-right.get("extension",0),x+44.65)
            validate_plan(p,laser_face_profile(p))

    def test_fill_is_one_action(self):
        p = layout(dict(bin="213",mode="fill",width=300,height=300))
        self.assertNotIn("mode",p["settings"])
        self.assertEqual((p["settings"]["columns"],p["settings"]["rows"]),(3,4))
        self.assertEqual(layout(p["settings"]),p)
        edited = layout(dict(p["settings"],rows=3))
        self.assertEqual(edited["count"],18)
        self.assertEqual(edited["settings"]["width"],300)

    def test_invalid(self):
        for d in (dict(name="../other"),dict(name="CON"),dict(columns=0),dict(rows=1.2),dict(bin="219"),
                  dict(vertical=float("nan")),dict(mode="fill",width=100),dict(shape="circle")):
            with self.assertRaises(ValueError):
                configuration(dict({"name":"test"},**d))

    def test_configuration_and_regeneration(self):
        import working
        with TemporaryDirectory() as tmp:
            root=Path(tmp)/"config"
            doc=configuration(dict(name="Blue Shelf",bin="211",columns=3,rows=2,shape="rectangle",width=300.25,height=210.5))
            self.assertEqual(doc["id"],"oobb_organization_storage_drawer_unit_laser_array_blue_shelf_v9")
            path=root/doc["id"]/"working.yaml"
            path.parent.mkdir(parents=True)
            path.write_text(yaml.safe_dump(doc))
            with patch("drawer_layout.CONFIG",root):
                option,=selected_options("laser-arrays")
                self.assertEqual(record_id(option),doc["id"])
                working.run(output_dir=tmp,part="laser-blue_shelf",generate_stl=False)
                for parent in ("parts","parts_source"):
                    self.assertTrue((Path(tmp)/parent/doc["id"]/"working.yaml").is_file())
                from v9_array_laser import read_loops
                folder = Path(tmp)/"parts"/doc["id"]
                outline = read_loops(folder/"face.dxf")[0]
                for measured, specified in zip(outline.bounds,(0,0,300.25,210.5)):
                    self.assertAlmostEqual(measured,specified)
                self.assertTrue((folder/"wide_snap_beam.scad").is_file())
                self.assertIn("wide_snap_beam();",(folder/"assembly.scad").read_text())
                self.assertFalse((Path(tmp)/"parts"/doc["id"]/"tile.scad").exists())
            doc["plan"]["plates"][0]["holes"][0][0]=0
            path.write_text(yaml.safe_dump(doc))
            with self.assertRaises(ValueError):
                list(records(root))

    def test_gaps(self):
        for edge,corner in ((.1,2),(1.5,.2),(.5,1)):
            p=layout(dict(clearance=edge,corner=corner,vertical=8,bin="213",width=530))
            self.assertAlmostEqual(p["face"][0]+24+2*edge,p["W"])
            validate_plan(p,laser_face_profile(p))
            self.assertEqual(preview(p)["openings"].count("M"),p["count"]//2)

    def test_separate_209_tiles(self):
        record,=selected_options("tile-209")
        self.assertNotIn("plan",record)
        spec,parts=tile_shapes(record)
        self.assertEqual(set(parts),{"lower","upper"})
        self.assertEqual(spec["grid"], [1, 2])
        self.assertEqual(spec["repeat"], [90.5, 71])
        self.assertEqual(spec["opening"], [87.5, 28.5])
        self.assertEqual(spec["repeat"][0] - spec["opening"][0], 3)
        host, = selected_options("2x7")
        self.assertEqual(host["frame_definition"]["thickness_wall"], 1.8)
        self.assertEqual(spec["lap_depth"], 1.5)
        self.assertEqual(2*spec["lap_depth"], spec["panel"])
        self.assertEqual(parts["upper"].difference(parts["lower"]).area, 0)
        self.assertEqual(trial(spec,parts,3,4)["shared_beams"],17)
        self.assertEqual(trial(spec,parts,3,3)["copies"], {"A":5, "B":4})
        self.assertEqual(trial(spec,parts,2,2)["shared_beams"],4)
        self.assertEqual(trial(spec,parts,1,1)["open_edge_seats"],4)
        self.assertEqual(spec["above"],3)
        from shapely.affinity import translate
        from shapely.geometry import box
        for side, opposite, dx, dy in (("right","left",90.5,0), ("bottom","top",0,71)):
            x, y = spec["receivers"][side]
            u, v = spec["receivers"][opposite]
            self.assertAlmostEqual(u+dx, x)
            self.assertAlmostEqual(v+dy, y)
            shared = parts["lower"].intersection(translate(parts["lower"], dx, dy))
            self.assertEqual(parts["upper"].intersection(translate(parts["lower"], dx, dy)).area, 0)
            self.assertEqual(parts["lower"].intersection(translate(parts["upper"], dx, dy)).area, 0)
            r = spec["hole"]/2
            opening = box(x-r,y-r,x+r,y+r)
            rim = box(x-r-1.5,y-r-1.5,x+r+1.5,y+r+1.5).difference(opening)
            self.assertLess(rim.difference(shared).area, .001)
            self.assertLess(shared.intersection(opening).area, .001)

    def test_square_allowance_only_changes_printed_tile_holes(self):
        record, = selected_options("tile-209")
        host, = selected_options("2x7")
        spec, layers = tile_shapes(record)
        baseline = dict(record, module=dict(record["module"], hole_allowance_per_side=0))
        old, previous = tile_shapes(baseline)
        self.assertEqual(host["receiver_hole_width"], spec["laser_hole"])
        self.assertEqual((old["hole"], spec["hole"]), (5.2, 5.6))
        self.assertEqual(spec["receivers"], old["receivers"])
        self.assertTrue(layers["upper"].equals(previous["upper"]))
        self.assertTrue(layers["lower"].exterior.equals(previous["lower"].exterior))
        self.assertAlmostEqual(previous["lower"].area-layers["lower"].area, 4*(5.6**2-5.2**2))
        with self.assertRaises(ValueError):
            tile_shapes(dict(record, module=dict(record["module"], hole_allowance_per_side=-.1)))

    def test_tile_source_is_one_mirrored_pair_without_borders(self):
        import working
        record, = selected_options("tile-209")
        with TemporaryDirectory() as tmp:
            working.run(output_dir=tmp, part="tile-209", generate_stl=False)
            output = Path(tmp)/"parts"/record_id(record)
            self.assertEqual({p.name for p in output.glob("*.scad")},
                             {"3dpr.scad","3dpr_a.scad","3dpr_b.scad","example_2x2.scad","square_fit_gauge.scad"})
            self.assertNotIn("mirror(", (output/"3dpr_a.scad").read_text())
            plate = (output/"3dpr.scad").read_text()
            self.assertEqual(plate.count("tile_209_a();"),1)
            self.assertEqual(plate.count("tile_209_b();"),1)
            self.assertIn("mirror([1,0,0])", (output/"3dpr_b.scad").read_text())
            layout = (output/"example_2x2.scad").read_text()
            self.assertEqual(layout.count("tile_209_a();"), 2)
            self.assertEqual(layout.count("rotate([0,180,0]) tile_209_b();"), 2)

    def test_tall_tiles_and_nested_plates(self):
        from printed_module import stack_layout,check_stack
        from working_scad import tile_plate
        host, = selected_options("2x7")
        columns = []
        for record,n in zip(selected_options("tile-214"),(1,1,3),strict=True):
            levels = [tile_shapes(record,i) for i in range(n)]
            columns.append((Path("."),levels))
            source,positions,gap = tile_plate(levels)
            self.assertEqual(len(positions),2*n)
            self.assertGreaterEqual(gap,3)
            self.assertEqual(source.count("mirror("),n)
            for spec,shapes in levels:
                self.assertEqual(spec["repeat"],[90.5,71])
                self.assertEqual(shapes["lower"].geom_type,"Polygon")
                self.assertLess(shapes["upper"].difference(shapes["lower"]).area,.0001)
        report = check_stack(stack_layout(columns,3),host,None,False)
        self.assertEqual(report["drawers_per_face"],{"209":6,"213":3,"214":2})
        self.assertEqual(report["shared_beams"],12)
        self.assertEqual(report["minimum_seam_mm"],.2)
        self.assertEqual([s["opening_tops"] for s,_ in columns[-1][1]],[[3],[-68,38.5],[-32.5]])
        self.assertEqual(check_stack(stack_layout(columns[::-1],6),host,None,False)["shared_beams"],27)

    def test_214_only_and_transition(self):
        from printed_module import stack_layout,check_stack
        from working_scad import tile_plate
        host, = selected_options("2x7")
        def col(levels):
            return Path("."),levels
        for suffix,panel in (("",3),("-6mm",6)):
            small,medium,regular,transition = selected_options("tile-214-transition"+suffix)
            self.assertEqual(selected_options("tile-214-only"+suffix),[regular])
            pair = [tile_shapes(regular)]
            spec,shapes = pair[0]
            self.assertEqual(spec["grid"],[1,1])
            self.assertEqual(spec["repeat"],[90.5,106.5])
            self.assertEqual(spec["opening"],[87.5,97.5])
            self.assertEqual(spec["receivers"]["bottom"],[1.5,94])
            self.assertEqual(spec["lap_depth"],panel/2)
            self.assertEqual(check_stack(stack_layout([col(pair)]*3,3),host,None,False)["shared_beams"],12)
            main = [tile_shapes(transition,i) for i in range(3)]
            self.assertEqual([s["receivers"].get("right") for s,_ in main],[[92,23],[92,58.5],None])
            for levels in (pair,main):
                source,positions,gap = tile_plate(levels)
                self.assertEqual(len(positions),2*len(levels))
                self.assertGreaterEqual(gap,3)
                for s,d in levels:
                    self.assertLess(d["upper"].difference(d["lower"]).area,.00001)
            alt = dict(transition,module=dict(transition["module"],reverse_right=True))
            raised = [tile_shapes(alt,i) for i in range(2)]
            for s,d in raised:
                self.assertGreater(d["upper"].difference(d["lower"]).area,100)
            for left in (small,medium):
                grid = [col([tile_shapes(left)]),col(main),col(pair)]
                self.assertEqual(check_stack(stack_layout(grid,3),host,None,False)["shared_beams"],10)
                with self.assertRaises(ValueError):
                    check_stack(stack_layout(grid,6),host,None,False)
                grid[1] = col(main+raised+[main[2]])
                report = check_stack(stack_layout(grid,6),host,None,False)
                self.assertEqual(report["shared_beams"],23)
                self.assertEqual(report["minimum_seam_mm"],.2)

    def test_six_mm_faces_use_original_beam_length(self):
        from working_scad import full_depth_beam, frame_parameters
        host, = selected_options("2x7")
        thin = selected_options("tile-214")
        thick = selected_options("tile-214-6mm")
        self.assertEqual(len(thick),3)
        for base,record in zip(thin,thick,strict=True):
            self.assertNotEqual(record_id(record),record_id(base))
            self.assertEqual(record["container"],base["container"])
            params = frame_parameters(**full_depth_beam(record["original_beam"],**host))
            self.assertEqual(params["rail_length"],197)
            self.assertEqual(params["frame"]["assembled_depth"],209)
            for level in range(len(record["module"].get("levels",["full"]))):
                original,a = tile_shapes(base,level)
                spec,b = tile_shapes(record,level)
                self.assertEqual((spec["lap_depth"],spec["panel"]),(3,6))
                self.assertEqual(spec["receivers"],original["receivers"])
                for side in a:
                    self.assertTrue(a[side].equals(b[side]))

    def test_gap_joiner_schedule(self):
        from drawer_layout import beam_schedule
        stock = selected_options("joiner-beams")
        self.assertEqual([r["beam"]["gap_mm"] for r in stock],list(range(3,16)))
        for record in stock:
            gap = record["beam"]["gap_mm"]
            p = layout(dict(width=282.5+2*gap,rows=4))
            schedule = beam_schedule(p)
            self.assertEqual(schedule["joiner"],record["beam"])
            self.assertEqual(schedule["shared"],8)
            self.assertAlmostEqual(schedule["joiner"]["runner_mm"],6.2+gap)
            self.assertEqual(p["runner_extension"],schedule["joiner"]["extension_mm"])
            shared = [m for m in p["mounts"] if m.get("extension")]
            self.assertAlmostEqual(shared[0]["x"],p["first"][0]+p["opening"][0]/2+gap)
            validate_plan(p,laser_face_profile(p))
        self.assertEqual(beam_schedule(layout(dict(width=300)))["joiner"]["gap_mm"],9)
        self.assertEqual(beam_schedule(layout(dict(width=313)))["shared"],0)
        self.assertIsNone(beam_schedule(layout(dict(columns=1)))["joiner"])

    def test_web(self):
        from webserver.app import app
        with app.test_client() as client:
            page = client.get("/planner/")
            self.assertEqual(page.status_code,200)
            self.assertNotIn(b'name="mode"',page.data)
            self.assertNotIn(b'name="row_gap"',page.data)
            self.assertLess(page.data.index(b'name="height"'),page.data.index(b'id="fill"'))
            self.assertLess(page.data.index(b'id="fill"'),page.data.index(b'name="columns"'))
            res=client.post("/planner/preview",json=DEFAULTS)
            self.assertEqual(res.json["plan"]["count"],42)
            self.assertIn(b'beam-download',page.data)
            self.assertIsNone(res.json["beams"]["joiner"])
            small=client.post("/planner/preview",json=dict(width=288.5,rows=4)).json["beams"]
            self.assertEqual((small["shared"],small["joiner"]["runner_mm"]),(8,9.2))
            self.assertEqual(client.get("/planner/beams/16.stl").status_code,404)
            self.assertIn(b'Systempak 214',page.data)
            p = client.post("/planner/preview",json=dict(bin="214",width=888,mode="fill")).json["plan"]
            self.assertEqual(p["opening"],[87.5,97.5])
            self.assertEqual((p["settings"]["columns"],p["settings"]["rows"]),(9,8))
            self.assertEqual(p["count"],144)
            self.assertEqual(client.post("/planner/preview",json=dict(rows=0)).status_code,400)
            self.assertEqual(client.post("/planner/save",json=dict(name="../test")).status_code,400)
            self.assertEqual(client.post("/planner/save",json=dict(name="test"),
                                          headers={"Origin":"https://example.org"}).status_code,403)
            self.assertEqual(client.get("/planner/files/unknown/face.dxf").status_code,404)
