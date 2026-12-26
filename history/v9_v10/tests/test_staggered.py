"""Catalogue, common lattice and fit trials for V10."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from shapely.affinity import translate
from shapely.geometry import box
from working_oomp_populate import record_id, selected_options
from working_scad import staggered_profile, staggered_plug, frame_parameters
from staggered import beam_host, bed_position


class StaggeredTests(unittest.TestCase):
    def test_common_holes_and_interlocking_keys(self):
        for size in (3,6):
            panels = [r for r in selected_options(f"v10-{size}mm") if r["kind"]=="panel"]
            self.assertEqual([r["module"]["sku"] for r in panels],["209","213","214"])
            for r in panels:
                s=r["module"]
                pitch,h=s["repeat"]
                self.assertEqual((pitch,s["row"],2*s["lap_depth"]),(92.5,35.5,size))
                self.assertEqual(s["face"]["thickness_wall"],5)
                self.assertAlmostEqual((pitch-s["opening"][0]-s["seam"])/2,2.4)
                self.assertEqual(frame_parameters(**beam_host(r))["rail_length"],209-2*size)
                p,holes=staggered_profile(r)
                self.assertEqual(p.geom_type,"Polygon")
                self.assertEqual(len(p.interiors),len(holes)+len(s["opening_tops"]))
                self.assertAlmostEqual(p.distance(translate(p,0,h)),s["seam"])
                self.assertGreater(s["key_head"]-2*s["seam"],s["key_neck"])
                # Each overlying key reaches inside the larger cover footprint.
                at_joint=translate(p,0,h)
                for x in (0,pitch):
                    cy=h+s["cy"]-s["row"]
                    a=s["cover"]/2-.75
                    self.assertGreater(at_joint.intersection(box(x-a,cy-a,x+a,cy+a)).area,3)
            for left,right in product(panels,repeat=2):
                seats=[]
                for i,rec in enumerate((left,right)):
                    q=rec["module"]
                    width,height=q["repeat"]
                    shape,centres=staggered_profile(rec)
                    seats.append(sorted((x+i*width,y+j*height) for j in range(6//q["rows"])
                                        for x,y in centres if (x<width/2)==bool(i)))
                self.assertEqual(seats[0],seats[1])
                self.assertEqual(len(seats[0]),6)

    def test_border_capacity(self):
        for size in (3,6):
            options=selected_options(f"v10-{size}mm")
            for r in options:
                if r["kind"] not in ("border","spacer"):
                    continue
                profile,centres=staggered_profile(r)
                self.assertEqual(len(centres),r["seats"])
                bed_position(r["module"],profile)
                if r["seats"]>=7:
                    self.assertEqual(r["seats"],10 if r["angle"] else 7)
                    larger,_=staggered_profile(dict(r,seats=r["seats"]+1))
                    with self.assertRaises(ValueError):
                        bed_position(r["module"],larger)

    def test_fit_set_and_default(self):
        for size in (3,6):
            options=selected_options(f"v10-{size}mm")
            plugs=[r for r in options if r["kind"]=="plug"]
            kit,=[r for r in options if r["kind"]=="fit_set"]
            self.assertEqual([record_id(r) for r in plugs],[k["id"] for k in kit["samples"]])
            self.assertEqual([r["stem_mm"] for r in plugs],[i/10 for i in range(21,32)])
            self.assertNotIn("stem",record_id(plugs[5]))
            host=beam_host(kit)
            for plug in plugs:
                stem=plug["stem_mm"]
                _,cap=staggered_plug(host,plug["module"],stem,trial=stem!=2.6)
                self.assertEqual(cap["cover_width"],13.4)
                self.assertEqual(cap["stem_width"],stem)
                if stem!=2.6:
                    self.assertIn("plus" if stem>2.6 else "minus",record_id(plug))
                    self.assertIn(f"{stem:.1f}".replace(".","_")+"_mm_stem",record_id(plug))
            for outside in (2.1,3.1):
                with self.assertRaises(ValueError):
                    staggered_plug(host,kit["module"],outside)

    def test_independent_source_build(self):
        import working
        r,=selected_options("v10-6mm-214")
        with TemporaryDirectory() as tmp:
            working.run(output_dir=tmp,part=r["variant"],generate_stl=False)
            folder=Path(tmp)/"parts"/record_id(r)
            source=(folder/"3dpr_layered.scad").read_text()
            self.assertTrue(source.startswith("copies = 5;"))
            self.assertIn("use <3dpr.scad>",source)
            self.assertIn("part_height = 3;",source)
            self.assertIn("action_make_layered.py",(folder/"make_layered.bat").read_text())
            self.assertTrue((folder/"mixed.scad").is_file())
            self.assertFalse((folder/"3dpr_b.scad").exists())

    def test_material_bands_follow_the_rendered_height(self):
        import trimesh
        from action_make_layered import bands
        for step in (1.5,3):
            for copies in (1,4,5,7):
                height = step * copies
                mesh = trimesh.creation.box(extents=[10,20,height])
                mesh.apply_translation([0,0,height/2])
                layers = list(bands(mesh,step))
                self.assertEqual(len(layers),copies)
                for i,(low,high,slot,piece) in enumerate(layers):
                    self.assertEqual((low,high,slot),(step*i,step*(i+1),[2,4][i%2]))
                    self.assertAlmostEqual(piece.volume,200*step)
            plug = trimesh.creation.box(extents=[3,3,11.6])
            plug.apply_translation([0,0,5.8])
            self.assertEqual(list(bands(plug,step))[-1][1],11.6)
