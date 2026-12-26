"""Index of published V210 production records."""
from working_oomp_populate import record_id
from presentation.staggered import index


def write_index(root, records):
    lines = ["# Systempak drawer panels · V210", "",
             "[Assembly and beam selection](ARRAY_PLANNER.md) · [Build and print](BUILD.md) · [Earlier releases](history/README.md)", "",
             "The side walls overlap across the 3 mm gap. Each wall is 2.8 mm wide at the lip and stops 0.2 mm short of the adjacent opening. Use the same orientation in every column.", ""]
    panels = [r for r in records if r["part_role"]=="staggered"]
    if panels:
        lines.extend(index(panels))
    beams = [r for r in records if r["part_role"]=="joiner_beam"]
    if beams:
        lines += ["## Joiner beams", "", "Choose the face thickness at the beam hole first. The two spans and latch positions keep the assembled depth at 209 mm. Both printed face sizes use the default 3 mm gap.", "",
                  "| Gap | Runner width | 3 mm face · 203 mm span | 6 mm face · 197 mm span |",
                  "| ---: | ---: | --- | --- |"]
        by_size = {(r["beam"]["gap_mm"],r["face_mm"]):r for r in beams}
        for gap in sorted({g for g,_ in by_size}):
            files = []
            for face in (3,6):
                r = by_size.get((gap,face))
                if r is None:
                    files.append("—")
                    continue
                base = "parts/"+record_id(r)
                label = f"**{gap} mm default**" if r["is_default"] else f"{gap} mm"
                width = r["beam"]["runner_mm"]
                files.append(f"[STL]({base}/3dpr.stl) · [3MF]({base}/working.3mf) · [Source]({base}/3dpr.scad)")
            lines.append(f'| {label} | {width:g} mm | {" | ".join(files)} |')
    for r in records:
        if r["part_role"]=="laser_array":
            lines += ["",f'[{r["product_name"]}](parts/{record_id(r)}/README.md)']
    (root/"README.md").write_text("\n".join(lines)+"\n",encoding="utf8")
