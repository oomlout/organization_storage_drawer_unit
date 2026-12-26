"""Current catalogue boundaries and generation entry points."""
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml
import working
import working_oomp
import working_oomp_populate as population
import working_scad as cad


class V9CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.parts = {p["variant"]: p for p in population.get_current_options()}

    def test_distinct_current_records(self):
        self.assertTrue({"1x1", "2x2", "2x7", "joiners"} <= self.parts.keys())
        self.assertEqual(len({population.record_id(p) for p in self.parts.values()}), len(self.parts))
        for p in self.parts.values():
            self.assertEqual(p["version"],10 if p["part_role"]=="staggered" else 9)
        with self.assertRaises(ValueError):
            population.selected_options("unit_1_wide_2_tall")

    def test_frame_grids_and_quantities(self):
        for size, counts in {"1x1": (2,0,4), "2x2": (8,4,5), "2x7": (28,17,4)}.items():
            with self.subTest(size=size):
                p = cad.frame_parameters(**self.parts[size])
                self.assertEqual((p["frame"]["drawer_count"], p["bom"]["snap_beam"], p["bom"]["screw_beam"]), counts)
                self.assertNotIn("joiners", p)
                self.assertNotIn("countersink_setback", p.get("corner_fixing", {}))
                self.assertEqual(p["panel_thickness"], 3)
                self.assertAlmostEqual(p["rail_length"], 203)
                self.assertAlmostEqual(p["frame"]["assembled_depth"], 209)
                self.assertEqual(sum(p["cap_quantities"].values()), 2 * counts[1])
                self.assertTrue(all(batch["count"] > 0 for batch in p["print_batches"].values()))

    def test_three_mm_clip_stack(self):
        p = cad.frame_parameters(**self.parts["2x2"])
        t, cap, screw = p["trials"][0], p["front_plug"], p["screw"]
        self.assertEqual(p["panel_thickness"], 3)
        self.assertAlmostEqual(t["shoulder_y"], 3.1)
        self.assertAlmostEqual(t["spring_length"], 8.7)
        self.assertAlmostEqual(cap["panel_stop_y"]-3, .05)
        self.assertGreater(cap["cap_inner_y"],t["tip_y"])
        self.assertAlmostEqual(3-screw["beam_engagement"]-screw["adapter_engagement"],.1)

    def test_laser_caps_use_selected_width_only_on_three_mm_sheet(self):
        selected = population.selected_options("laser-caps")
        self.assertEqual({r["variant"]: r["laser_cap"]["count"] for r in selected},
                         {"2x2": 8, "2x7": 34, "array-3x3": 306, "cabinet-3x3": 306})
        frame = self.parts["2x7"]
        laser = dict(frame, connector_view=population.LASER_CAP)
        fit = cad.component_parameters(**laser)["front_plug"]
        self.assertEqual(fit["stem_width"], 3.00)
        self.assertAlmostEqual(fit["expanded_neck_width"] - frame["receiver_hole_width"], .20)
        self.assertEqual(cad.component_parameters(**frame)["front_plug"]["stem_width"], 2.60)
        with self.assertRaisesRegex(ValueError, "3 mm face"):
            cad.component_parameters(**dict(laser, panel_thickness=3.1))
        with self.assertRaisesRegex(ValueError, "Front cap needs room"):
            cad.component_parameters(**dict(laser, laser_cap=dict(frame["laser_cap"], stem_width=3.10)))

    def test_front_clip_strip_is_independent_of_production(self):
        record, = population.selected_options("front-clip-strip")
        self.assertEqual(record["compatible_frames"], ["2x2", "2x7"])
        solids, samples = cad.front_clip_strip(**record)
        self.assertEqual([s["width_mm"] for s in samples], [2.60, 2.65, 2.70, 2.75, 2.80])
        self.assertEqual(set(solids), {"front_clip_strip", "sample_71", "receiver_3_0",
                                       *(s["component"] for s in samples)})
        self.assertEqual(record["front_plug"], self.parts["2x7"]["front_plug"])
        self.assertEqual(record["front_plug"]["stem_width"], 2.60)
        self.assertEqual(record["panel_thickness"], 3)
        with self.assertRaisesRegex(ValueError, "Front cap needs room"):
            cad.front_clip_strip(**dict(record, strip=dict(record["strip"], widths_mm=[2.6, 2.85])))

    def test_wide_strip_allows_interference_only_on_trial_caps(self):
        wide, = population.selected_options("front-clip-strip-wide")
        original = self.parts["front-clip-strip"]
        self.assertNotEqual(population.record_id(wide), population.record_id(original))
        _, samples = cad.front_clip_strip(**wide)
        self.assertEqual([s["width_mm"] for s in samples], [2.9, 3.0, 3.1, 3.2, 3.3])
        self.assertEqual(wide["front_plug"], original["front_plug"])
        with self.assertRaisesRegex(ValueError, "Front cap needs room"):
            cad.front_clip_strip(**dict(wide, strip=dict(wide["strip"], widths_mm=[2.9, 3.4])))
        with self.assertRaisesRegex(ValueError, "Front cap needs room"):
            cad.component_parameters(**dict(self.parts["2x7"], strip=wide["strip"],
                                            connector_view="front_plug_square",
                                            front_plug=dict(wide["front_plug"], stem_width=2.9)))

    def test_new_tray_family_reaches_the_catalogue_and_manual(self):
        from presentation.catalogue import write_index, tray_name
        tray = dict(population.TRAYS["systempak_209_100_ml"], name="Test pot", capacity_ml=150,
                    dimensions_mm={"across": 95, "height": 31, "depth": 110},
                    layouts={"test-1x3": {"grid": (1, 3), "mounts": "top_braces"}})
        with patch.dict(population.TRAYS, {"test_150_ml": tray}):
            record, = population.selected_options("test-1x3")
            self.assertEqual(record["drawer_count"], 6)
            self.assertEqual(record["taxonomy_5"], "test_150_ml")
            self.assertNotIn("corner_fixing", record)
            self.assertIn("150 ml", tray_name(record))
            with TemporaryDirectory() as tmp:
                write_index(Path(tmp), [record])
                index = (Path(tmp) / "README.md").read_text(encoding="utf-8")
                self.assertIn(population.record_id(record) + "/presentation.jpg", index)
                self.assertIn("Test pot", index)

    def test_joiner_is_an_independent_accessory(self):
        accessory = self.parts["joiners"]
        self.assertEqual(accessory["part_role"], "accessory")
        self.assertTrue({"1x1", "2x2"} <= set(accessory["compatible_frames"]))
        self.assertEqual([p["variant"] for p in population.selected_options("joiners")], [*accessory["compatible_frames"], "joiners"])
        self.assertEqual([p["variant"] for p in population.selected_options("2x7")], ["2x7"])
        self.assertNotIn("corner_fixing", self.parts["2x7"])
        plywood = self.parts["plywood-joint"]
        self.assertNotEqual(population.record_id(accessory), population.record_id(plywood))
        self.assertEqual(plywood["compatible_frames"], accessory["compatible_frames"])

    def test_joiners_use_the_four_outer_beam_screws(self):
        from v9_beam_joints import dimensions, pattern, cap_pattern

        for size in self.parts["joiners"]["compatible_frames"]:
            p = cad.frame_parameters(**self.parts[size])
            hx, upper, lower, inset = dimensions(p)
            mounts = {(m["x"],m["hole_y"]) for m in p["frame_mounts"] if m["kind"] == "screw_beam"}
            for x in (-hx,hx):
                for y in (upper,lower):
                    self.assertIn((x,y),mounts)
            _, (holes, _, wood) = cap_pattern(p, population.CABINET_DESIGN, "bottom", corner=True)
            self.assertAlmostEqual(hx+wood[0],p["frame"]["width_total"]/2+6)
            self.assertEqual(holes,[[0,0]])
            pitch = round(p["frame"]["height_total"] - lower + upper, 5)
            paired, outline, pilot = pattern("plywood_double", inset, pitch)
            self.assertEqual(paired, [[0,0],[0,pitch]])
            self.assertEqual(pilot, [inset + 6, pitch / 2])
            self.assertAlmostEqual(hx+outline[2], p["frame"]["width_total"]/2+12)
            self.assertEqual(p["screw"]["length"],20)

    def test_make_all_order_and_stale_files(self):
        with TemporaryDirectory() as tmp, chdir(tmp):
            stale = Path("parts_source/retired_v7/working.yaml")
            stale.parent.mkdir(parents=True)
            stale.write_text("version: 7")
            retired = Path("parts/retired_v7/working.yaml")
            retired.parent.mkdir(parents=True)
            retired.write_text("version: 7")
            with patch("v9_manufacturing.frame_outputs") as draw:
                working.run(part="1x1", output_dir=tmp, generate_stl=False)
            self.assertEqual(draw.call_count, 1)
            self.assertEqual(draw.call_args.args[1]["variant"], "1x1")
            self.assertEqual(stale.read_text(), retired.read_text())
            self.assertEqual(list(retired.parent.iterdir()), [retired])
            canonical = population.record_id(self.parts["1x1"])
            self.assertEqual(sorted(p.name for p in Path("parts").iterdir()), sorted([canonical, "retired_v7"]))
            path = Path("parts_source") / canonical / "working.yaml"
            source = yaml.safe_load(path.read_text())
            source["oobb_details"]["version"] = 7
            path.write_text(yaml.safe_dump(source))
            with self.assertRaisesRegex(ValueError, "Stale part definition"):
                working_oomp.main(part="1x1")

    def test_default_output_follows_the_project_when_launched_elsewhere(self):
        with TemporaryDirectory() as tmp, chdir(tmp), patch.object(population, "main") as populate:
            populate.side_effect = lambda **kwargs: self.assertEqual(Path.cwd(), Path(working.__file__).resolve().parent)
            working.run(part="1x1", run_oomp=False, run_scad=False)
            populate.assert_called_once_with(part="1x1")
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_archive_is_protected(self):
        with self.assertRaisesRegex(ValueError, "archive"):
            working.run(output_dir=Path(working.__file__).parent / "history" / "parts")


if __name__ == "__main__":
    unittest.main()
