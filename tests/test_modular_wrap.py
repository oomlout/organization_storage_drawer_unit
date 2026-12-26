"""Named plywood cabinets share the manufacturing plan used in the web UI."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
from unittest.mock import patch
from modular_layout import DEFAULTS, definition
from working_oomp_populate import selected_options
from webserver.app import app
from webserver.routes.wrap_planner import preview


class WorkshopTests(unittest.TestCase):
    def test_workshop_publication(self):
        from presentation.wrap_book import check_publication
        from presentation.catalogue import WORKSHOP_FILES
        from working_oomp_populate import record_id
        kit,=selected_options("wrap-workshop_214")
        root=Path(__file__).resolve().parents[1]
        base=root/"parts"/record_id(kit)
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)/"parts"/base.name
            folder.mkdir(parents=True)
            landing=Path(tmp)/"README.md"
            copyfile(root/"README.md",landing)
            for name in (*WORKSHOP_FILES,"README.md","drilling.csv","cuts.svg","cuts.dxf"):
                copyfile(base/name,folder/name)
            check_publication(folder,kit["plan"])
            for name in ("cut-sheet.pdf","cut-list.pdf","cuts.csv","assembly.pdf","assembly.html"):
                (folder/name).unlink()
                with self.assertRaisesRegex(ValueError,"Missing workshop file"):
                    check_publication(folder,kit["plan"])
                copyfile(base/name,folder/name)
            csv=folder/"cuts.csv"
            csv.write_text(csv.read_text().replace("593.0","599.0"))
            with self.assertRaisesRegex(ValueError,"Cut list differs"):
                check_publication(folder,kit["plan"])
            copyfile(base/"cuts.csv",csv)
            copyfile(base/"print-list.pdf",folder/"assembly.pdf")
            with self.assertRaisesRegex(ValueError,"assembly guide"):
                check_publication(folder,kit["plan"])
            copyfile(base/"assembly.pdf",folder/"assembly.pdf")
            viewer=folder/"assembly.html"
            original=viewer.read_text(encoding="utf8")
            viewer.write_text(original.replace('download="assembly.pdf"','download="other.pdf"'),encoding="utf8")
            with self.assertRaisesRegex(ValueError,"offline attachment assembly.pdf"):
                check_publication(folder,kit["plan"])
            viewer.write_text(original.replace('id="page-05"','id="page-06"'),encoding="utf8")
            with self.assertRaisesRegex(ValueError,"HTML differs from PDF page 5"):
                check_publication(folder,kit["plan"])
            viewer.write_text(original.replace('src="data:', 'src="https://example.org/',1),encoding="utf8")
            with self.assertRaisesRegex(ValueError,"external resource"):
                check_publication(folder,kit["plan"])
            copyfile(base/"assembly.html",viewer)
            for readme in (landing,folder/"README.md"):
                original=readme.read_text(encoding="utf8")
                readme.write_text(original.replace("assembly.pdf","wrong.pdf"),encoding="utf8")
                with self.assertRaisesRegex(ValueError,"assembly.pdf link"):
                    check_publication(folder,kit["plan"])
                readme.write_text(original,encoding="utf8")

    def test_workshop_plan(self):
        kit, = selected_options("wrap-workshop_214")
        p=kit["plan"]
        self.assertEqual(p,preview(DEFAULTS)["plan"])
        self.assertEqual((p["count"],p["capacity_ml"]),(72,39600))
        self.assertEqual((p["width"],p["height"],p["depth"]),(593,668,209))
        self.assertEqual([b["length"] for b in p["boards"]],[593,644,593,644])
        self.assertEqual(p["trim"],dict(panels=12,keys_per_panel=2,cut_y=.1,projection=7.6))
        self.assertEqual(p["origin"],[23.5,14.5])
        top,right,bottom,left=p["boards"]
        self.assertEqual(top["cross"],[36,557])
        self.assertEqual(left["cross"],[24,620])
        for a,b in ((top,bottom),(left,right)):
            self.assertEqual(a["cross"],b["cross"])
            self.assertEqual(a["pilots"],b["pilots"])
        self.assertEqual(left["y"],top["height"])
        self.assertEqual(left["y"]+left["length"],bottom["y"])
        self.assertEqual(top["pilots"],[115.5,206,296.5,387,477.5])
        self.assertEqual(left["pilots"],[61,167.5,274,380.5,487,593.5])
        self.assertEqual(p["edges"],[10,6,2])
        self.assertEqual((len(p["rails"]),len(p["anchors"])),(126,22))
        self.assertEqual([p["bom"][k] for k in ("screw_beam","snap_beam","plug","panel")],[22,104,208,72])
        self.assertEqual(set(p["bom"]),set(kit["catalog"]))
        self.assertTrue(kit["catalog"]["snap_beam"].endswith("6_mm_face_3_mm_gap_v210_default"))
        self.assertEqual(p["hardware"]["wood_4x12"],44)

    def test_grid_and_hardware(self):
        for sku,rows,tiles in (("209",4,2),("213",3,3),("214",2,2)):
            p=preview(dict(DEFAULTS,bin=sku,columns=3,rows=rows))["plan"]
            self.assertEqual(p["count"],6*rows)
            self.assertEqual(p["bom"]["panel"],6*tiles)
            self.assertEqual(sum(p["edges"])*4,len(p["rails"]))
            self.assertEqual(sum(len(b["pilots"]) for b in p["boards"]),len(p["anchors"]))
            self.assertEqual(sum(v for k,v in p["bom"].items() if k.startswith("mount_")),2*len(p["anchors"]))
        for invalid in (dict(name="../x"),dict(bin="209",rows=3),dict(columns=0),dict(rows=25)):
            with self.assertRaises(ValueError):
                definition(dict(DEFAULTS,**invalid))

    def test_arms_reach_boards_and_clear_corner_grips(self):
        arms={o["kind"]:o["reach"] for o in selected_options("wrap-hardware") if "reach" in o}
        for sku,rows in (("209",2),("209",4),("213",1),("213",2),("214",1),("214",6)):
            p=preview(dict(DEFAULTS,bin=sku,columns=3,rows=rows))["plan"]
            for a in p["anchors"]:
                side=a["side"]
                dist=dict(left=a["x"],right=p["width"]-a["x"],top=a["y"],bottom=p["height"]-a["y"])[side]
                self.assertEqual(dist,arms["mount_side" if side in ("left","right") else "mount_"+side])
                length=p["height"] if side in ("left","right") else p["width"]
                self.assertGreater(min(a["offset"],length-a["offset"]),43.6+10)
            self.assertEqual(p["bom"]["mount_side"],4*p["grid"][1])

    def test_workshop_routes(self):
        with app.test_client() as client:
            key=definition(DEFAULTS)[0]
            listing=client.get("/planner/modular/status/"+key).json["files"]
            for file in ("assembly.html","assembly.pdf"):
                self.assertIn(file,listing)
                with client.get(f"/planner/modular/files/{key}/{file}") as response:
                    self.assertEqual(response.status_code,200)
                    if file.endswith(".html"):
                        self.assertIn("attachment",response.headers["Content-Disposition"])
            self.assertIn(b'Layered modules',client.get("/planner/").data)
            self.assertEqual(client.get("/").location,"/planner/")
            self.assertEqual(client.get("/planner/modular/files/unknown/assembly.pdf").status_code,404)
            self.assertEqual(client.post("/planner/modular/preview",json=dict(DEFAULTS,rows=0)).status_code,400)
            self.assertEqual(client.post("/planner/modular/save",json=DEFAULTS,headers={"Origin":"https://example.org"}).status_code,403)
            self.assertEqual(client.post("/planner/modular/save",json=dict(DEFAULTS,columns=5)).status_code,409)
            with patch("webserver.routes.wrap_planner.Thread") as worker, patch("webserver.routes.wrap_planner.states",{}):
                from webserver.routes.planner import _build
                try:
                    result=client.post("/planner/modular/save",json=DEFAULTS)
                    self.assertEqual(result.status_code,202)
                    worker.return_value.start.assert_called_once()
                    self.assertEqual(client.get("/planner/modular/status/"+result.json["id"]).json["state"],"building")
                finally:
                    if _build.locked():
                        _build.release()
