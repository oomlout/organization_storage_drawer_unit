from collections import Counter
from copy import deepcopy
import unittest

import numpy as np

from v9_cabinet import plan
from working_oomp_populate import BEAM_ADAPTERS, CABINET, get_current_options, selected_options
from working_scad import cabinet_beam_adapter, frame_parameters


class CabinetTest(unittest.TestCase):
    def test_beam_adapter_is_optional_and_cabinet_only(self):
        host, cabinet = selected_options(CABINET)
        self.assertEqual(selected_options(BEAM_ADAPTERS), [cabinet])
        self.assertEqual([r for r in get_current_options() if "beam_adapter" in r], [cabinet])
        a = cabinet["beam_adapter"]
        self.assertEqual((a["snap_ends"], a["screw_ends"]), (306, 72))
        before = deepcopy(host)
        solids, original = cabinet_beam_adapter(a, **host)
        self.assertEqual(host, before)
        self.assertEqual(set(solids), {a["cap"], a["spacer"]})
        current, old = frame_parameters(**host), frame_parameters(**original)
        self.assertEqual(old["rail_length"], 197)
        self.assertEqual(old["rail_length"] + 2*a["spacer_mm"], current["rail_length"])
        self.assertEqual(old["frame"]["assembled_depth"], current["frame"]["assembled_depth"])
        self.assertAlmostEqual(old["trials"][0]["shoulder_y"], 6.1)
        self.assertAlmostEqual(old["front_plug"]["stem_depth"], 14.6)
        self.assertAlmostEqual(old["front_plug"]["cup_depth"], current["front_plug"]["cup_depth"])
        self.assertAlmostEqual(old["screw"]["beam_engagement"], 2.95)
        with self.assertRaisesRegex(ValueError, "stack"):
            cabinet_beam_adapter(dict(a, spacer_mm=2.9), **host)
        with self.assertRaisesRegex(ValueError, "stack"):
            cabinet_beam_adapter(a, **dict(host, beam_depth_reduction_per_end=0))
        with self.assertRaisesRegex(ValueError, "wall"):
            cabinet_beam_adapter(dict(a, width_mm=6), **host)

    def test_bare_array_fittings_cover_both_faces(self):
        from v9_array import plan as array_plan
        from working_oomp_populate import ARRAY
        host, array = selected_options(ARRAY)
        self.assertEqual(host["variant"], "2x7")
        _, _, _, pieces, units = array_plan(array, host)
        self.assertEqual(len(units), 9)
        self.assertEqual(Counter(p.name for p in pieces), dict(array_unit=9, floor_strip=24,
                         screw_adapter=8, edge_across=8, edge_upright=8, tee4=8,
                         beam_screw=72, beam_nut=72))

    def test_single_laser_sheet_fits_wrapper_and_preserves_tier_datum(self):
        from v9_cabinet import array_grid
        from v9_array_laser import SIDE_CLEARANCE, RUNNER_CLEARANCE
        from working_scad import array_laser_outline
        from working_scad_container_cutout import array_laser_gaps

        host, cabinet = selected_options(CABINET)
        cfg = cabinet["cabinet"]
        p, case, _, _, _, _ = plan(cabinet, host)
        centres, _, strips = array_grid(cfg, p)
        outline = array_laser_outline(p, cfg, SIDE_CLEARANCE)
        x0, y0, x1, y1 = outline.bounds
        self.assertAlmostEqual(case["inside_w"] - (x1 - x0), 2 * SIDE_CLEARANCE)
        self.assertAlmostEqual(case["inside_h"] - (y1 - y0), cfg["top_gap_mm"])
        slots = list(array_laser_gaps(p, cfg, centres, strips, RUNNER_CLEARANCE))
        self.assertEqual(len(slots), 12)
        for slot in slots:
            x0, y0, x1, y1 = slot.bounds
            self.assertAlmostEqual(x1 - x0, p["frame"]["opening_width"])
            self.assertAlmostEqual(y1 - y0, cfg["runner_mm"] + 2 * RUNNER_CLEARANCE)
            self.assertTrue(outline.contains(slot))
        self.assertEqual(len({round(slot.centroid.y, 3) for slot in slots}), 2)

    def test_corner_hardware_and_sheet_dimensions(self):
        host, cabinet = selected_options(CABINET)
        self.assertEqual(host["variant"], "2x7")
        _, params, _, _, pieces, units = plan(cabinet, host)
        self.assertEqual(len(set(units)), 9)
        self.assertAlmostEqual(params["cap_w"] - params["inside_w"], 24)
        self.assertAlmostEqual(params["cap_w"], 617.4)
        self.assertEqual(cabinet["cabinet"]["side_gap_mm"], 0)
        self.assertAlmostEqual(params["inside_h"], 665.5)
        for right in (False, True):
            for bottom in (False, True):
                joint = [
                    p
                    for p in pieces
                    if p.name in ("dowel", "wood_30")
                    and (p.matrix[0, 3] > 0) == right
                    and (p.matrix[1, 3] > 0) == bottom
                ]
                self.assertEqual(Counter(p.name for p in joint), {"dowel": 3, "wood_30": 2})
                self.assertEqual(sorted(p.matrix[2, 3] for p in joint), params["stations"])
        counts = Counter(piece.name for piece in pieces)
        self.assertEqual((counts["beam_screw"], counts["beam_nut"], counts["wood_16"]), (72, 72, 24))
        self.assertEqual((counts["plywood_double"], counts["tee4"]), (8, 8))
        self.assertEqual(sum(n for k, n in counts.items() if k.startswith("plywood_seam_")), 8)
        self.assertEqual(sum(n for k, n in counts.items() if k.startswith("plywood_corner_")), 8)
        self.assertEqual(sorted(n for k, n in counts.items() if k.startswith("plywood_corner_")), [2] * 4)
        self.assertEqual(len(params["retainer_y"]), 2)
        xs = sorted({x for x, _ in units})
        outer = (params["cap_w"] - params["t"]) / 2
        np.testing.assert_allclose(
            params["cap_retainer_x"],
            [-outer, (xs[0] + xs[1]) / 2, (xs[1] + xs[2]) / 2, outer],
            atol=0.001,
            rtol=0,
        )
        self.assertEqual(params["tie_t"],3)
        for plate in pieces:
            if plate.name.startswith(("plywood_corner_", "plywood_seam_")):
                self.assertAlmostEqual(np.linalg.det(plate.matrix[:3, :3]), 1, msg=plate.name)
        # Cross-check every front/rear screw axis against the manufacturing drill schedules.
        expected = []
        for panel in pieces:
            if panel.name == "cap":
                pilots = [(x, params["t"] / 2) for x in params["cap_retainer_x"]]
            elif panel.name == "side":
                pilots = [(params["t"] / 2, y) for y in params["retainer_y"]]
            else:
                continue
            for x, y in pilots:
                for z in (-params["tie_t"], params["depth"] + params["tie_t"]):
                    expected.append(tuple(np.round((panel.matrix @ [x, y, z, 1])[:3], 5)))
        actual = [tuple(np.round(v.matrix[:3, 3], 5)) for v in pieces if v.name == "wood_16"]
        self.assertCountEqual(actual, expected)
        proud = deepcopy(cabinet)
        proud["cabinet"]["cap_overhang_mm"] = 12
        self.assertAlmostEqual(plan(proud, host)[1]["cap_w"], params["cap_w"] + 24)
