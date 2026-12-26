"""User-facing print and assembly notes for the staggered face family."""
from working_oomp_populate import record_id


def elevation(folder,s,shapes,mounts):
    from matplotlib.figure import Figure
    from matplotlib.patches import Polygon,Rectangle
    paper,ink,teal,blue,gold="#FAF9F5","#203639","#00B1B7","#285473","#FEC601"
    fig=Figure(figsize=(12,8),dpi=140,facecolor=paper)
    fig.text(.055,.916,f"Staggered panels    /    {s['panel']:g} mm face",size=23,color=ink,weight="bold")
    fig.text(.055,.86,"One orientation for every drawer. Set the middle column one sheet farther back.",size=13,color=ink)
    ax=fig.add_axes([.04,.075,.61,.735])
    ax.set_aspect("equal")
    ax.axis("off")
    for key,level,poly in sorted(shapes,key=lambda p:p[1],reverse=True):
        color = [teal,blue][level] if key.isdigit() else gold
        ax.add_patch(Polygon(poly.exterior.coords,facecolor=color,edgecolor=ink,lw=.54))
        for ring in poly.interiors:
            ax.add_patch(Polygon(ring.coords,facecolor=paper,edgecolor=ink,lw=.44))
    pitch=s["repeat"][0]
    row=s["row"]
    for i,(sku,n) in enumerate((("209",6),("214",2),("213",3))):
        cx=(i+.5)*pitch
        ax.text(cx,-12,f"{n} × {sku}",ha="center",size=13,weight="bold",color=ink)
    ax.set_xlim(-12,3*pitch+12)
    ax.set_ylim(6*row+5,-21)
    x=.68
    fig.text(x,.747,"Depth at a shared beam",color=ink,weight="bold",size=14)
    fig.text(x,.707,"Section viewed from above",color=ink,size=11)
    section=fig.add_axes([x,.49,.277,.18])
    section.set_xlim(-19,19)
    section.set_ylim(9,-7)
    section.axis("off")
    for left,y,w,color in [(-19,0,25.7,teal),(-6.7,3,25.7,blue)]:
        for start,end in ((left,-1.3),(4.3,left+w)):
            section.add_patch(Rectangle((start,y),end-start,3,facecolor=color,edgecolor=ink))
    section.add_patch(Rectangle((-6.7,-3.5),13.4,3.5,facecolor=gold,edgecolor=ink))
    section.text(0,-4.4,"Flat cover",ha="center",color=ink,size=10)
    section.text(1.5,8.4,"Beam seat",ha="center",color=ink,size=10)
    for i,(col,text) in enumerate(((teal,"Front sheet"),(blue,"Recessed sheet"),(gold,"Edge spacers and strips"))):
        y=.422-.047*i
        fig.add_artist(Rectangle((x,y),.016,.022,transform=fig.transFigure,facecolor=col))
        fig.text(x+.026,y+.001,text,color=ink,size=11)
    fig.text(x,.245,f"Each sheet is {s['lap_depth']:g} mm thick.",color=ink,weight="bold",size=12)
    fig.text(x,.191,"Seat the keys before fitting the beams.",color=ink,size=11)
    fig.text(x,.142,f"{len(mounts)} beams   /   {2*len(mounts)} plugs for both faces",color=ink,size=11)
    fig.savefig(folder/"mixed.png")
    fig.savefig(folder/"mixed.svg")


def guide(folder,record,a,report,export):
    s = record["module"]
    kind = record["kind"]
    face = s["panel"]
    height = a["part_height_mm"]
    links = ["[OpenSCAD](3dpr.scad)","[Adjustable stack](3dpr_layered.scad)","[Rebuild stack](make_layered.bat)"]
    if export:
        links = ["[STL](3dpr.stl)","[Bambu Studio](working.3mf)"]+links
        links.extend(["[Stack STL](3dpr_layered.stl)","[Two-material project](3dpr_layered.3mf)"])
    notes = []
    extra = ""
    if kind in ("plug","fit_set"):
        notes.append(f"Print the {s['cover']:g} mm flat cover against the bed. Use the {face:g} mm face version with a {s['span']:g} mm beam. Keep the wide rim away from the opening.")
        if kind=="fit_set":
            notes.append("The row runs from the narrowest stem on the left to the widest on the right in print coordinates. Start with the centre plug. Mark the samples before lifting them. The loose and tight samples are fit trials. Stop if the arms bind.")
            extra = "\n| Position | Stem | Change | Individual part |\n| ---: | ---: | ---: | --- |\n"
            for i,v in enumerate(record["samples"],1):
                name=v["id"]
                link=name+(".stl" if export else ".scad")
                extra+=f'| {i} | {v["stem_mm"]:.1f} mm | {v["delta_mm"]:+.1f} mm | [File]({link}) |\n'
        else:
            notes.append(f'The stem is {record["stem_mm"]:.1f} mm wide. The hook pocket and insertion depth stay fixed.')
            if record["delta_mm"]:
                notes.append("Fit trial only. A loose stem can leave the arms unlocked. A tight stem can bind. Check it on a spare beam first.")
    else:
        notes.append(f"Print flat as supplied. This piece is {height:g} mm thick. Two mating layers make a {face:g} mm face at the square. Use a {s['span']:g} mm beam for the {s['column_gap']:g} mm column gap and a matching V210 plug.")
        if kind=="panel":
            if export:
                links.append(f"[{s['span']:g} mm default beam](../{record['joiner_beam_id']}/3dpr.stl)")
            notes.append(f"Use the same panel in every column, with the keys and wide lips at the top. Repeat {s['repeat'][0]:g} mm across and {s['repeat'][1]:g} mm down. Lower the keys into the sockets of the panel above before inserting beams.")
            notes.append("Alternate the depth by column. Keep all pieces of a column in one plane. The adjacent column sits one sheet forward. Align the squares on both faces and latch each pair of overlapping pads with a beam. Fill each unmatched outer seat with one spacer or a matching border strip.")
            if s["sku"]=="214":
                extra = "\n![Three sizes sharing a single grid](mixed.png)\n\n[Assembly source](mixed.scad)\n"
                if export:
                    links.append("[Mixed face](mixed.3mf)")
                notes.append("For the illustrated face use three 209 panels, two 214 panels and three 213 panels. The left edge takes one six-seat strip. The right edge takes two pairs bridging the seams and one spacer at each end. Repeat for the back in the same through-view. Use 24 beams and 48 plugs.")
        elif kind=="spacer":
            notes.append("Fill the missing layer at an unpaired beam seat. Align the offset square with its mate. Use one per unmatched seat per face. Omit the spacer where a border strip already supplies the second layer.")
        else:
            notes.append(f'This strip joins {record["seats"]} consecutive beam seats at {s["row"]:g} mm pitch. Centre it across a seam to tie panels together. Place the spine on the outside and turn the strip over for the opposite edge. Use the spare layer of the face.')
            if record["angle"]:
                notes.append("Keep the diagonal orientation on the 256 mm plate. Undo the 45 degree print rotation at assembly.")
    notes.append(f"Edit copies in 3dpr_layered.scad (default {s['copies']}) and keep layer_gap at zero. Run make_layered.bat in the checkout to rebuild 3dpr_layered.stl and 3dpr_layered.3mf. The stack starts with teal PLA on filament 2, then alternates with black PETG on filament 4 every {s['lap_depth']:g} mm. Confirm the AMS tray mapping when sending. Use working.3mf for one level.")
    if kind in ("plug","fit_set"):
        notes.append("Use working.3mf for functional plugs. The stacked project is experimental. Its fixed-height changes run through each plug and can let the stems separate. It enables supports under the projecting covers.")
    text="\n\n".join(notes)+"\n"
    (folder/"printing.txt").write_text(text,encoding="utf8")
    (folder/"README.md").write_text(f"# {record['product_name']}\n\n"+" · ".join(links)+"\n\n"+text+extra+"\n[Checks](validation.json)\n",encoding="utf8")


def index(records):
    lines = ["## V210 staggered panels","","Use a 3 mm gap beam on the 90.5 mm column pitch. Alternate the depth by column. Run make_layered.bat in a part folder to regenerate the stack from 3dpr_layered.scad. Stacks alternate teal PLA (2) and black PETG (4) every half face thickness. Print functional plugs in a single material.",""]
    for size in (3,6):
        entries = [r for r in records if r["module"]["panel"]==size]
        if not entries:
            continue
        lines += [f"### {size} mm face · {entries[0]['module']['span']:g} mm beams","","| Part | Print | Layered source |","| --- | --- | --- |"]
        for r in entries:
            if r.get("delta_mm"):
                continue
            base="parts/"+record_id(r)
            lines.append(f'| [{r["product_name"]}]({base}/README.md) | [STL]({base}/3dpr.stl) · [3MF]({base}/working.3mf) | [Stack]({base}/3dpr_layered.scad) · [Layered 3MF]({base}/3dpr_layered.3mf) |')
        lines.append("")
        plugs=[r for r in entries if r["kind"]=="plug"]
        if plugs:
            lines += ["Individual plug stems in mm","", " · ".join(f'[{r["stem_mm"]:.1f}](parts/{record_id(r)}/3dpr.stl)' for r in plugs),""]
    return lines
