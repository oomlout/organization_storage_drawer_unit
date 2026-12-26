"""Publish laser faces, V9 beam brackets, shelf corners and the installed assembly."""
import json
from collections import Counter
from drawer_layout import ROOT, COLUMN_GAP, UPRIGHT_PITCHES, beam_schedule
import ezdxf
from shapely.geometry import box, Point, LineString, Polygon
from shapely import affinity
from working_scad import (laser_face_profile, laser_joint, array_laser_solid, laser_assembly,
                          laser_bracket_shapes, laser_hardware)

CORNER = json.loads((ROOT/"source_file"/"laser_brackets"/"corner.json").read_text())


def placed_profiles(p):
    """Project the front hardware from the same outlines and poses used by the solids."""
    shapes = laser_bracket_shapes(p)
    for name,pose in laser_hardware(p):
        (a,b,_,x),(c,d,_,y),_ = pose
        def xy(u,v):
            return round(x+a*u+b*v,5),round(y+c*u+d*v,5)
        if name=="corner_l":
            outline = Polygon(CORNER["outline"])
            wood = [(*xy(h["x"],h["y"]),h["r"]) for h in CORNER["holes"]]
            beams = []
        else:
            holes,(l,t,r,h),pilot = shapes[name]
            outline = box(l+2,t+2,r-2,h-2).buffer(2)
            for i,j in holes:
                outline = outline.union(LineString([(i,j),(i+(-3 if i else 3),j)]).buffer(4.1))
            wood = [(*xy(*pilot),3.25)]
            beams = [xy(*hole) for hole in holes]
        yield name,affinity.affine_transform(outline,[a,b,c,d,x,y]),wood,beams


def hardware_svg(p):
    elements = []
    for name,body,wood,beams in placed_profiles(p):
        colour = "#285473" if beams else "#121212"
        label = name.replace("_"," ").replace("m6","M6")
        elements.append(f'<g data-bracket="{name}"><title>{label}</title>'
                        f'<path fill="{colour}" stroke="#121212" stroke-width=".35" d="{path_data(body.exterior)}"/>')
        for x,y,r in wood:
            elements.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="white"><title>M6 / {x:g}, {y:g} mm</title></circle>')
        for x,y in beams:
            elements.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#FEC601"><title>M3 / {x:g}, {y:g} mm</title></circle>')
        elements.append("</g>")
    return "".join(elements)


def dimensions(p):
    """Annotate the bracket envelope and the two visible clockwise board spans."""
    w,h = p["outer"]
    W,H = p["W"],p["H"]
    x,y = (W-w)/2,(H-h)/2
    scale = max(w,h)/370
    margin = 16*scale
    boards = {v["side"]:v for v in p["boards"]}
    bottom,right = boards["Bottom"],boards["Right"]

    def arrow(kind, start, angle, length, direction):
        board = kind=="Board"
        colour = "#975018" if board else "#214445"
        label = f'{kind} {round(length,3):.3f}'.rstrip("0").rstrip(".")+" mm"
        n = length/scale
        # Keep the arrowheads visible even on the short side of a rectangle.
        font = min(10.5,max(8,(n-18)/(.58*len(label))))
        outside = n < 18+.58*len(label)*font
        baseline = direction*11 if outside else 0
        pos = f'translate({start[0]} {start[1]}) rotate({angle}) scale({scale})'
        return (f'<g data-dimension="{kind.lower()}" transform="{pos}" fill="{colour}">'
                f'<path stroke="{colour}" stroke-width=".8" fill="none" '
                f'd="M0 0H{n} M0 {direction*3}v{-direction*16} M{n} {direction*3}v{-direction*16}"/>'
                f'<path d="M0 0l6 -2.4v4.8z M{n} 0l-6 -2.4v4.8z"/>'
                f'<text x="{n/2}" y="{baseline+font*.34}" text-anchor="middle" '
                f'font-family="Segoe UI,Arial,sans-serif" font-size="{font}" font-weight="600" '
                f'paint-order="stroke" stroke="#f8faf9" stroke-width="5" stroke-linejoin="round">{label}</text></g>')

    return (arrow("Overall",(x,y-margin),0,w,-1)
            +arrow("Overall",(x-margin,y+h),-90,h,-1)
            +arrow("Board",(bottom["x"],y+h+margin),0,bottom["length"],1)
            +arrow("Board",(x+w+margin,right["y"]+right["h"]),-90,right["length"],1))


def elevation(p,profile):
    w,h = p["outer"]
    pad = max(w,h)*35/370
    x,y = (p["W"]-w)/2-pad,(p["H"]-h)/2-pad
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+2*pad}mm" height="{h+2*pad}mm" viewBox="{x} {y} {w+2*pad} {h+2*pad}">']
    for v in p["boards"]:
        svg.append(f'<rect x="{v["x"]}" y="{v["y"]}" width="{v["w"]}" height="{v["h"]}" fill="#E3BD88" stroke="#895927" stroke-width=".4"/>')
    path = "".join(path_data(ring) for ring in [profile.exterior,*profile.interiors])
    svg.append(f'<path fill="#00B1B7" fill-rule="evenodd" d="{path}"/>')
    return "".join(svg)+hardware_svg(p)+dimensions(p)+"</svg>"


def path_data(ring):
    return "M"+" ".join(f"{x:.5f},{y:.5f}" for x,y in ring.coords[:-1])+"Z"


def preview(p):
    profile = laser_face_profile(p)
    return dict(plan=p, beams=beam_schedule(p), hardware=hardware_svg(p), dimensions=dimensions(p), outline=path_data(profile.exterior), openings="".join(
        path_data(h) for h in list(profile.interiors)[:p["count"]//2]))


def validate_plan(p, profile):
    b = p["bracket"]
    t = b["stock"]
    W,H = p["W"],p["H"]
    boards = [box(v["x"],v["y"],v["x"]+v["w"],v["y"]+v["h"]) for v in p["boards"]]
    from shapely import unary_union
    wrap = unary_union(boards)
    if abs(sum(v.area for v in boards)-wrap.area)>1e-5 or wrap.symmetric_difference(box(0,0,W,H).difference(box(t,t,W-t,H-t))).area>1e-5:
        raise ValueError("Open or overlapping spiral.")
    if p["settings"]["shape"]=="square" and len({v["length"] for v in p["boards"]})!=1:
        raise ValueError("Unequal square boards.")
    if len(p["corners"]) != 4 or b["id"] != CORNER["id"]:
        raise ValueError("Refresh the shelf bracket snapshot.")
    installed = []
    centres = []
    plates = iter(p["plates"])
    minimum = 1e6
    for name,body,pilots,beams in placed_profiles(p):
        if any(body.intersects(other) for other in installed):
            raise ValueError("Brackets overlap.")
        installed.append(body)
        if any(not wrap.contains(Point(x,y).buffer(r)) for x,y,r in pilots):
            raise ValueError("A fixing misses the timber.")
        if beams:
            plate = next(plates)
            centres.extend(beams)
            if (any(abs(u-v)>.00002 for u,v in zip(pilots[0],plate["m6"])) or
                    any(abs(u-v)>.00002 for hole,pos in zip(sorted(beams),plate["holes"]) for u,v in zip(hole,pos))):
                raise ValueError("Bracket axes disagree with the beam or plywood.")
        else:
            minimum = min(minimum,profile.distance(body))
    if minimum < p["settings"]["corner"]-1e-5:
        raise ValueError("Corner clamp cannot seat.")
    left,top,right,bottom = profile.bounds
    if any(abs(a-b)>1e-6 for a,b in zip((right-left,bottom-top),(p["settings"]["width"],p["settings"]["height"]))):
        raise ValueError("Cut outline differs from the specified face size.")
    if p["upright_pitch"] is not None and p["upright_pitch"] not in UPRIGHT_PITCHES:
        raise ValueError("Unknown V9 upright pitch.")
    openings = list(profile.interiors)[:p["count"]//2]
    cols = p["settings"]["columns"]
    for i,ring in enumerate(openings):
        if i%cols:
            space = ring.bounds[0]-openings[i-1].bounds[2]
            if space < COLUMN_GAP-1e-6 or abs(space-p["column_gap"])>1e-6:
                raise ValueError("Check the spacing between columns.")
    x0,y0,_,_ = openings[0].bounds
    _,_,x1,y1 = openings[-1].bounds
    if abs(x0+x1-W)>1e-5 or abs(y0+y1-H)>1e-5:
        raise ValueError("Tote openings must have equal opposing margins.")
    screws = {(m["x"],m["y"]) for m in p["mounts"] if m["screw"]}
    receivers = [tuple(hole) for plate in p["plates"] for hole in plate["holes"]]
    if set(receivers)!=screws or len(centres)!=len(screws) or {m["side"] for m in p["plates"]} != {"left","right","top","bottom"}:
        raise ValueError("Missing bracket or unmatched screw receiver.")
    return dict(centred_openings=True, face_mm=p["face"], column_gap_mm=p["column_gap"], bracket_inset_mm=p["inset"], corner_clearance_mm=round(minimum,4),
                edge_joints_per_face=len(p["plates"]), screw_beams=len(screws), corners_per_face=len(p["corners"]),
                contours=1+len(profile.interiors), spiral_closed=True)


def build(folder,record,export):
    from v9_array_laser import match_contours, read_loops, mesh_loops
    from v9_manufacturing import openscad, write_json
    p = record["plan"]
    profile = laser_face_profile(p)
    report = validate_plan(p,profile)
    (folder/"assembly.svg").write_text(elevation(p,profile),encoding="utf8")
    sources = laser_joint(folder,p,export)
    laser_assembly(folder,p,profile,sources,export)
    # DXF +Y up. Keep the assembly's actual left/right orientation.
    profile = affinity.translate(affinity.scale(profile,1,-1,origin=(0,0)),
                                 -profile.bounds[0],profile.bounds[3])
    doc = ezdxf.new("R2010",units=4)
    doc.layers.new("CUT",dxfattribs={"color":1})
    contours = [Polygon(r) for r in [profile.exterior,*profile.interiors]]
    for loop in contours:
        doc.modelspace().add_lwpolyline(list(loop.exterior.coords)[:-1],close=True,dxfattribs={"layer":"CUT"})
    target = folder/"face.dxf"
    doc.saveas(target)
    report["dxf_error_mm"] = match_contours(contours,read_loops(target))
    w,h = p["face"]
    paths = "".join(path_data(r) for r in [profile.exterior,*profile.interiors])
    (folder/"face.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}"><path transform="translate(0 {h}) scale(1 -1)" stroke="black" stroke-width=".01" fill="none" d="{paths}"/></svg>')
    source = folder/"face.scad"
    source.write_text(array_laser_solid(target.name,p["panel"]))
    if export:
        from v9_cabinet import solid
        import trimesh
        mesh = source.with_suffix(".stl")
        openscad(source,mesh,"--export-format=binstl")
        report["mesh_error_mm"] = match_contours(contours,mesh_loops(mesh,p["panel"]))
        for name,(_,_,wood) in laser_bracket_shapes(p).items():
            joint = folder/(name+".stl")
            body = trimesh.load_mesh(joint)
            if not body.is_watertight and (body.area_faces==0).any():
                body.update_faces(body.area_faces>0)
                body.remove_unreferenced_vertices()
                if body.is_volume:
                    body.export(joint)
            if not body.is_volume or body.body_count!=1:
                raise ValueError(f"Disconnected joint {name}")
            for z in (.05,1.5,2.95):
                loops = [Polygon(r) for r in solid(joint).slice(z).to_polygons()]
                bore = min(loops,key=lambda l:l.centroid.distance(Point(wood)))
                if bore.centroid.distance(Point(wood))>.001 or abs(bore.bounds[2]-bore.bounds[0]-6.5)>.001:
                    raise ValueError(f"Expected straight M6 hole in {name}.")
        report["m6_bore_mm"]=6.5
    screws = report["screw_beams"]
    quantities = Counter(name for back in (False,True) for name,_ in laser_hardware(p,back))
    snaps = len(p["mounts"])-screws
    schedule = beam_schedule(p)
    wide = schedule["shared"]
    wide_screws = schedule["wide_screw"]
    write_json(folder/"validation.json",report)
    write_json(folder/"assembly.json",dict(p,beams=schedule,bom=dict(screw_beams=screws-wide_screws,wide_screw_beams=wide_screws,snap_beams=snaps-wide,wide_snap_beams=wide,
               m6_joints=2*len(p["plates"]),laser_caps=2*snaps,faces=2,**quantities)))
    lines = [record["product_name"], f'{p["count"]} bins across both faces. {p["bin_spec"]["container"]}',
             f'Cut face.dxf twice in {p["panel"]} mm stock, {w:g} x {h:g} mm. SVG is an alternative.',
             f'Opening margins inside the plywood are {p["margins"]["side"]:g} mm left and right and {p["margins"]["end"]:g} mm top and bottom.',
             f'Upright squares are {p["inset"]:g} mm inside the plywood. Top and bottom squares are {p["cap_insets"]["top"]} and {p["cap_insets"]["bottom"]} mm in.',
             "Turn the two top screw beams +90 degrees clockwise and the bottom two -90 degrees in the front elevation.",
             "Keep the wide lips at the top and the offset holes aligned through both faces.",
             "Apply kerf compensation in CAM. Check one 5.2 mm square on scrap.",
             "Spiral boards viewed from the front, each covers the next end clockwise."]
    lines.insert(3,f'Allow {p["settings"]["clearance"]:g} mm on each side of the face. Overall including brackets is {p["outer"][0]} x {p["outer"][1]} mm.')
    if p["column_gap"] is not None:
        lines.insert(3,f'Leave {p["column_gap"]:.5f} mm between column openings.')
    if p["upright_pitch"]:
        lines.insert(4,f'Use the {p["upright_pitch"]} mm V9 double pitch on the uprights.')
    if wide_screws:
        lines.insert(4,f'Print {wide_screws} x wide_screw_beam.stl for the uprights. Turn the left beams end for end so both runners extend inward.')
    if wide:
        beam = schedule["joiner"]
        lines.insert(4,f'Print {wide} x {beam["gap_mm"]} mm gap joiner beams ({beam["runner_mm"]:g} mm runner). The same beam is supplied here as wide_snap_beam.stl.')
    for board in p["boards"]:
        lines.append(f'{board["side"]}  {board["length"]:g} x {p["depth"]} x {p["stock"]} mm')
    lines.extend([f'Fit four {p["bracket"]["id"]} at the front and four corner_l_mirror at the rear.',
                  "Seat the long edge grip on the continuous board. Use the corner bracket as a drilling template.",
                  f'Use {snaps-wide} standard V9 snap beams, {screws-wide_screws} standard V9 screw beams, {2*snaps} laser caps and {2*screws} M3 x 20 screws and nuts.',
                  "Print these brackets for both faces. Beam brackets replace the outside adapters.",
                  *[f"{qty} x {name}.stl" for name,qty in quantities.items()],
                  "The straight M6 clearance goes to the plywood centreline. The countersunk M3 goes to the beam.",
                  "Use a suitable M6 anchor in the board. Test on scrap first. Corner fasteners are separate.",
                  "M6 centres in mm from outside left and top of the timber, viewed from the front for both faces."])
    for m in p["plates"]:
        lines.append(f'{m["side"].title()}  X {m["m6"][0]:g}  Y {m["m6"][1]:g}  {m["part"]}')
    lines.append("Bin heights are catalogue dimensions. Lip taper and catch fit need a physical trial.")
    notes = "\n".join(lines)+"\n"
    (folder/"printing.txt").write_text(notes,encoding="utf8")
    (folder/"README.md").write_text("# "+record["product_name"]+"\n\n[Laser DXF](face.dxf) · [Assembly](assembly.svg) | [OpenSCAD](assembly.scad)\n\n"+notes.replace("\n","  \n"),encoding="utf8")
