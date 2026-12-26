"""Post-CAD publication for complete units and the catalogue."""
import json
from pathlib import Path
from working_oomp_populate import get_current_options,selected_options,record_id
from presentation.catalogue import write_index,workshop_links


def main(**kwargs):
    part=kwargs.get("part")
    root=Path.cwd()
    cabinets=[]
    for record in selected_options(part):
        folder=root/"parts"/record_id(record)
        if not (folder/"validation.json").is_file():
            if record["part_role"]=="modular_wrap":
                raise ValueError(f'Build {record["variant"]} before publishing its guide.')
            continue
        def data(name):
            return json.loads((folder/name).read_text(encoding="utf8"))
        if record["part_role"]=="modular_wrap":
            from presentation.wrap_book import publish
            if kwargs.get("recheck"):
                from drawer_components.modular_wrap import verify_published
                from working_svg import drawings
                verify_published(folder,record)
                drawings(folder,record["plan"])
            for key,source in record["catalog"].items():
                if key=="panel" or key.startswith("edge_"):
                    stack=(root/"parts"/source/"3dpr_layered.scad").read_text(encoding="utf8")
                    stack=stack.replace("<3dpr.scad>",f"<{key}.scad>").replace(" for make_layered.bat","")
                    (folder/"cad"/(key+"_layered.scad")).write_text(stack,encoding="utf8")
            p=record["plan"]
            jobs=data("print/jobs.json")
            report=data("validation.json")
            if not report["meshes"] or data("assembly.json")["settings"]!=p["settings"]:
                raise ValueError("Rebuild the named setup before refreshing its guide.")
            publish(folder,record,jobs,report)
            cabinets.append(record)
            s=p["settings"]
            lines=[f'# {s["name"]} · Systempak {s["bin"]}',"",
                   workshop_links(),"",
                   "Download the HTML file and open it locally. Choose **Full PDF** to save all 12 pages, or **Workshop files** for the cut sheets, patterns and lists. Everything in the viewer works offline.","",
                   "The guide includes the plywood cut list on page 4, the drilling map on page 5 and corner joints on page 6.","",
                   f'{s["columns"]} × {s["rows"]} open drawers per face. {p["count"]} pots across both sides. The 12 mm plywood wrap measures {p["width"]:g} × {p["height"]:g} × 209 mm before fittings.',"",
                   "![Assembled cabinet](studio.jpg)","",
                   f'The top and bottom run the full width. Fit the sides between them. Trim both tabs flush on the {p["trim"]["panels"]} top-row panels across both faces. Leave all lower tabs intact. [Trimmed reference](cad/installed_top.stl)',"",
                   "[Contact sheet](contact-sheet.jpg) · [Booklet preview](booklet-pages.jpg) · [Step-by-step text](assembly-instructions.md)","",
                   "[DXF](cuts.dxf) · [Cut map](cuts.svg) · [Drill positions](drilling.csv)","",
                   "[Assembly](assembly.scad) · [Blender scene](assembly.blend) · [Elevation](assembly.svg) · [All placements](assembly.json) · [Fit checks](validation.json)","",
                   "## Print schedule","",
                   "Open the 3MF as a project. Check that slot 2 is teal PLA and 4 is black PETG. Slots 1 and 3 carry black and yellow hardware. Keep the relaxed snap beam for printing.","",
                   "| Plate | Pieces | Runs | Total | Slot |","| --- | ---: | ---: | ---: | --- |"]
            for j in jobs:
                lines.append(f'| [{j["file"]}](print/{j["file"]}) | {j["per_plate"]} | {j["runs"]} | {j["quantity"]} | {j["slot"]} |')
            lines+=["","## Loose parts","","| Model | Qty | Files |","| --- | ---: | --- |"]
            for k,n in p["bom"].items():
                extra=f' · [Stack](cad/{k}_layered.scad)' if k=="panel" or k.startswith("edge_") else ""
                lines.append(f'| {k.replace("_"," ")} | {n} | [STL](cad/{k}.stl) · [SCAD](cad/{k}.scad){extra} |')
            lines+=["","![Inside the frame](skeleton.jpg)","","![Exploded assembly](exploded.jpg)","","![Mount detail](detail.jpg)","","![Rear bank](reverse.jpg)","","AI-assisted design. Print and fit a sample before making a complete set. [Build notes](README_AI.md)"]
            (folder/"README.md").write_text("\n".join(lines)+"\n",encoding="utf8")
        elif record["part_role"]=="staggered":
            from presentation.staggered import guide
            guide(folder,record,data("assembly.json"),data("validation.json"),True)
        key=record_id(record)
        definition=f'../../config/part_details/{key}/working.yaml' if record["part_role"]!="laser_array" else f'../../config/{key}/working.yaml'
        notes=[f'# {record["product_name"]} · Build notes',"","[Overview](README.md) · [Source definition]("+definition+") · [Checks](validation.json)","",
               f'Rebuild with `python action_make_all.py --part {record["variant"]}` from the project root.',"",
               "This is an AI-assisted V210 design. The shared dimensions are in [v210_profile.yaml](../../v210_profile.yaml). Units are millimetres. CAD and slicer checks do not establish print tolerances, real pot fit or load capacity."]
        if record["part_role"] in ("modular_wrap","wrap_hardware"):
            notes.extend(["","Shelf brackets use the 12 mm long M6 corner and its mirror from oomlout_oobb_part_organize_shelf_unit_version_5. Check stock thickness, screw reach and edge bores on an offcut before production. The packaging model is an estimate."])
        (folder/"README_AI.md").write_text("\n".join(notes)+"\n",encoding="utf8")
    published=[r for r in get_current_options() if (root/"parts"/record_id(r)/"README.md").is_file()]
    write_index(root,published)
    for record in cabinets:
        from presentation.wrap_book import check_publication
        check_publication(root/"parts"/record_id(record),record["plan"])
