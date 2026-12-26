"""Publish the two V210 workflows from the current catalogue."""
from working_oomp_populate import record_id
from presentation.staggered import index


WORKSHOP_FILES = {
    "assembly.html": "Offline assembly guide (HTML)",
    "assembly.pdf": "Full assembly guide (PDF)",
    "cut-sheet.pdf": "Cut sheet (PDF)",
    "cut-list.pdf": "Cut list (PDF)",
    "cuts.csv": "Cut list (CSV)",
    "print-list.pdf": "Print list (PDF)",
}


def workshop_links(prefix=""):
    return " · ".join(f"[{label}]({prefix}{file})" for file,label in WORKSHOP_FILES.items())


def write_index(root, records):
    units=[r for r in records if r["part_role"]=="modular_wrap"]
    lines=["# Double-sided drawer workshop · V210","",
           "Build a plywood cabinet around interchangeable Systempak drawers. The default kit uses staggered 3 mm sheets. At each beam, two sheets meet to make a 6 mm face.","",
           "Run `python webserver/app.py` and open [Layered modules](http://127.0.0.1:5703/planner/) or [Laser cut](http://127.0.0.1:5703/planner/laser).",
           "", "[Planning and dimensions](ARRAY_PLANNER.md) · [Build and print](BUILD.md) · [Source map](README_AI.md) · [Archive](history/README.md)", ""]
    units.sort(key=lambda item:item["variant"]!="wrap-workshop_214")
    if units:
        lines.extend(["## Assembly guides and cut sheets", "",
                      "Download the HTML file and open it in a browser. It includes the complete PDF, print list, cutting patterns and drilling coordinates for offline use.", ""])
        for r in units:
            base="parts/"+record_id(r)+"/"
            lines.extend([f'**[{r["product_name"]}]({base}README.md)** · '+workshop_links(base),""])
    for r in units:
        p=r["plan"]
        d=p["settings"]
        base="parts/"+record_id(r)
        lines.extend([f'## {d["name"]} · Systempak {d["bin"]}',"",
            f'{d["columns"]} × {d["rows"]} drawers on each face, {p["count"]} pots in total. The plywood measures {p["width"]:g} × {p["height"]:g} × {p["depth"]:g} mm before brackets.',"",
            f'Cut two {p["boards"][0]["length"]:g} mm full-width boards and two {p["boards"][1]["length"]:g} mm uprights. Trim the projecting tabs flush on the {p["trim"]["panels"]} top-row panels only.',"",
            f'[![Assembled {d["name"]}]({base}/studio.jpg)]({base}/README.md)',"",
            f'[Kit and print schedule]({base}/README.md) · [DXF]({base}/cuts.dxf) · [Drilling coordinates]({base}/drilling.csv) · [Contact sheet]({base}/contact-sheet.jpg) · [Blender scene]({base}/assembly.blend)',""])
    panels=[r for r in records if r["part_role"]=="staggered"]
    if panels:
        lines.extend(index(panels))
    hardware=[r for r in records if r["part_role"]=="wrap_hardware" or
              (r["part_role"]=="joiner_beam" and r["face_mm"]==6)]
    if hardware:
        lines.extend(["## Joiner beams and plywood mounts","",
            "Use the 197 mm snap beam with a plug at each end. At the yellow positions in the assembly diagram, fit the screw beam with two M3 nuts and a pair of return brackets. Check the hardware on an offcut before printing the batch.","",
            "| Part | Model | Source |","| --- | --- | --- |"])
        for r in hardware:
            base="parts/"+record_id(r)
            lines.append(f'| [{r["product_name"]}]({base}/README.md) | [STL]({base}/3dpr.stl) | [SCAD]({base}/3dpr.scad) |')
    lines.extend(["","## Laser cut","",
        "Use the [laser planner](http://127.0.0.1:5703/planner/laser) to size a continuous 3 mm face and export its cut paths. The laser planner selects a 203 mm beam by the gap between columns.",""])
    laser=[r for r in records if r["part_role"]=="joiner_beam" and r["face_mm"]==3]
    lines.append(" · ".join(f'[{r["beam"]["gap_mm"]} mm](parts/{record_id(r)}/3dpr.stl)' for r in sorted(laser,key=lambda x:x["beam"]["gap_mm"])))
    for r in records:
        if r["part_role"]=="laser_array":
            lines.extend(["",f'[{r["product_name"]}](parts/{record_id(r)}/README.md)'])
    (root/"README.md").write_text("\n".join(lines)+"\n",encoding="utf8")
