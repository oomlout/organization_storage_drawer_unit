"""Systempak half-lap tiles and the 71 to 106.5 mm transition column."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import trimesh
from shapely import get_parts
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box

from working_scad import tile_shapes, tile_source, tile_gauge, frame_parameters, v9_beam_to_frame
from working_oomp_populate import record_id, selected_options


def placements(spec, columns, rows):
    width, height = spec["repeat"]
    for j in range(rows):
        for i in range(columns):
            yield ("B" if (i+j)%2 else "A"), i*width, j*height


def trial(spec, layers, columns, rows):
    """Alternate the full footprint and recessed core at each half of the face."""
    bed, core = layers["lower"], layers["upper"]
    if core.difference(bed).area > .001:
        raise ValueError("Upper tile layer projects beyond the bed layer")
    offsets = list(placements(spec, columns, rows))
    holes = Counter()
    gaps = []
    for hand in ("A", "B"):
        parts = []
        for kind, x, y in offsets:
            layer = bed if kind == hand else core
            parts.append(translate(layer, x, y))
        gaps.extend(a.distance(b) for a, b in combinations(parts, 2))

    seats = [Polygon(ring) for ring in bed.interiors if Polygon(ring).area < 2*spec["hole"]**2]
    if len(seats) != 4:
        raise ValueError("Each tile needs four closed beam holes on the bed")
    for side, (cx, cy) in spec["receivers"].items():
        r = spec["hole"]/2
        square = box(cx-r, cy-r, cx+r, cy+r)
        if min(h.symmetric_difference(square).area for h in seats) > .001:
            raise ValueError(f"Incorrect {side} beam hole")
        collar = box(cx-r-1.5, cy-spec["lap_reach"], cx+r+1.5, cy+r+1.5).difference(square)
        if collar.difference(bed).area > .001 or collar.intersection(core).area > .001:
            raise ValueError(f"Incomplete or double-thickness {side} lap")
        for hand, x, y in offsets:
            holes[round(x+cx, 4), round(y+cy, 4), hand] += 1
    if gaps and min(gaps) < spec["seam"]-.001:
        raise ValueError("Insufficient in-plane clearance between tiles")
    shared = (columns-1)*rows + (rows-1)*columns
    paired = sum(hand == "A" and (x,y,"B") in holes for x,y,hand in holes)
    if paired != shared or max(holes.values()) != 1:
        raise ValueError("Each internal beam must join one A and one B")
    return dict(tiles=len(offsets), copies=dict(Counter(k for k,_,_ in offsets)),
                bays=spec["grid"][1]*len(offsets), shared_beams=shared, open_edge_seats=len(holes)-2*paired,
                minimum_seam_mm=round(min(gaps), 4) if gaps else None)


def check_beams(folder, spec, host, fixtures, beam_file=None):
    """Mount all four neighbours of the centre tile on both faces."""
    from v9_cabinet import solid
    tiles = {hand: solid(folder / (name+".stl")) for hand, name in spec["files"].items()}
    dx, dy = spec["repeat"]
    # The installed B is a real half-turn of the printed mesh about Y.
    tiles["B"] = tiles["B"].rotate((0,180,0)).translate((dx,0,spec["panel"]))
    grid = [tiles[hand].translate((x-dx,y-dy,0)) for hand,x,y in placements(spec,3,3)]
    return check_installed(grid, spec["receivers"].values(), spec, host, fixtures,beam_file=beam_file)


def check_installed(grid, mounts, spec, host, fixtures, passages=(), beam_file=None):
    from v9_cabinet import solid
    from v9_validation import external_part, section
    from manifold3d import Manifold, Mesh
    p = frame_parameters(**host)
    depth = p["frame"]["assembled_depth"]
    beam = solid(beam_file or fixtures / "snap_beam.stl")
    cap = trimesh.load_mesh(fixtures / "front_plug_square.stl")
    tile_overlap = max(abs((a ^ b).volume()) for a,b in combinations(grid, 2))
    if tile_overlap > .001:
        raise ValueError("Assembled A and B overlap")
    bank = grid + [tile.translate((0,0,depth-spec["panel"])) for tile in grid]
    worst = 0
    checks = 0
    hardware = []
    for x, y in mounts:
        mount = dict(x=x, hole_y=y)
        installed = beam.transform(np.array(v9_beam_to_frame(p, mount, "snap_beam"))[:3])
        hardware.append(installed)
        for piece in bank:
            worst = max(worst, abs((installed ^ piece).volume()))
            checks += 1
        for rear in (False, True):
            plug = external_part(cap, p, mount, "snap_beam", rear)
            if passages:
                hardware.append(Manifold(Mesh(plug.vertices.astype("float32"), plug.faces.astype("uint32"))))
            # Only the stem goes through the face. Its section must clear both tabs.
            z = depth - spec["panel"]/2 if rear else spec["panel"]/2
            stem = section(plug, z)
            r = spec["hole"]/2
            if stem.is_empty or not box(x-r, y-r, x+r, y+r).contains(stem):
                raise ValueError("Cap does not fit through the paired receiver")
    if worst > .015:
        raise ValueError(f"Beam overlaps the tile by {worst:g} mm³")
    report = dict(installed_checks=checks, max_overlap_mm3=round(worst, 6),
                  tile_overlap_mm3=round(tile_overlap, 6), cap_stems_checked=2*len(mounts))
    if passages:
        peak = max(abs((sweep ^ piece).volume()) for sweep in passages for piece in bank+hardware)
        if peak > .001:
            raise ValueError(f"Open drawer passage obstructed by {peak:g} mm³")
        report.update(open_drawer_sweeps=len(passages), passage_overlap_mm3=round(peak,6))
    return report


def check_column_gap(spec, layers):
    """Measure both sides of the seam at the widest part of each drawer lip."""
    pitch, row = spec["pitch"]
    lip = spec["face"]["depth_lip"]
    widths = []
    for layer, other in (("lower","upper"), ("upper","lower")):
        pair = layers[layer].union(translate(layers[other], pitch, 0))
        for top in spec.get("opening_tops", (spec["top"], spec["top"]+row)):
            if top < 0:
                continue
            y = top + .75*lip
            across = LineString([(pitch-lip, y), (pitch+lip, y)])
            rails = sorted(get_parts(pair.intersection(across)), key=lambda r: r.bounds[0])
            if len(rails) != 2:
                raise ValueError("Expected two separate tile margins at the lip")
            widths.append(rails[1].bounds[2] - rails[0].bounds[0])
    if not np.allclose(widths, spec["column_gap"], atol=.001):
        raise ValueError(f"Unexpected distance between column openings: {widths}")
    return round(min(widths), 3) if widths else None


def measure_squares(profile, expected):
    """Measure the flats in both axes on the cut section of the STL."""
    sizes = []
    rings = [ring for part in get_parts(profile) for ring in part.interiors]
    for ring in sorted(rings, key=lambda r: r.bounds[0]):
        left, bottom, right, top = ring.bounds
        if right-left < 10:
            sizes.append([round(right-left, 3), round(top-bottom, 3)])
    if len(sizes) != len(expected) or not np.allclose(sizes, np.array(expected)[:,None], atol=.001):
        raise ValueError(f"Unexpected printed square sizes: {sizes}")
    return sizes


def check_print(target, spec, hand, layers):
    """Check both actual sections and reject any downward face above the bed."""
    from shapely.affinity import scale
    from v9_validation import section
    mesh = trimesh.load_mesh(target)
    if not mesh.is_volume or mesh.body_count != 1 or not np.allclose(mesh.bounds[:, 2], [0, spec["panel"]]):
        raise ValueError(f"Expected one watertight tile in {target.name}")
    suspended = (mesh.face_normals[:, 2] < -1e-6) & (mesh.triangles_center[:, 2] > .001)
    # Measure the downward projection. Float32 can tilt a vertical wall by
    # a few millionths of a radian where a round corner crosses a lap.
    underside = float(mesh.area_faces[suspended] @ -mesh.face_normals[suspended,2])
    expected_overhang = layers["upper"].difference(layers["lower"]).area
    if not spec.get("reverse_right") and expected_overhang > .00001:
        raise ValueError("Only alternate side tabs may need supports")
    if abs(underside-expected_overhang) > (.001 if spec.get("reverse_right") else .00001):
        raise ValueError(f"Unsupported underside in {target.name}: {underside:g} mm²")
    actual = {}
    for level, name in enumerate(("lower", "upper")):
        profile = section(mesh, (level+.5)*spec["lap_depth"])
        if hand == "B":
            profile = scale(profile, xfact=-1, origin=(spec["repeat"][0]/2, 0))
        if profile.symmetric_difference(layers[name]).area > .01:
            raise ValueError(f"Incorrect {name} layer in {target.name}")
        actual[name] = profile
    if abs(actual["upper"].difference(actual["lower"]).area-expected_overhang) > .001:
        raise ValueError(f"Incorrect tab overhang in {target.name}")
    count = len(spec["receivers"])
    raised = int(bool(spec.get("reverse_right") and "right" in spec["receivers"]))
    holes = measure_squares(actual["lower"], [spec["hole"]]*(count-raised))
    if raised:
        holes += measure_squares(actual["upper"], [spec["hole"]])
    return actual, dict(size_mm=mesh.extents.round(3).tolist(), bodies=mesh.body_count,
                        square_sizes_mm=holes,
                        unsupported_area_mm2=round(underside, 6), column_gap_mm=check_column_gap(spec, actual))


def gauge_outputs(folder, record, spec, export):
    import json
    from presentation.print_kit import generate, validate_slice
    from v9_manufacturing import write_solid
    from v9_validation import section
    name = spec["gauge_file"]
    write_solid(folder, name, tile_gauge(spec), export)
    if not export:
        return
    path = folder/(name+".stl")
    mesh = trimesh.load_mesh(path)
    if not np.allclose(mesh.bounds[:,2], [0,spec["lap_depth"]], atol=.001):
        raise ValueError("Gauge thickness must match one tab")
    sizes = measure_squares(section(mesh, spec["lap_depth"]/2), spec["gauge"]["widths"])
    with TemporaryDirectory(dir=folder) as tmp:
        kit = Path(tmp)
        generate(kit, record, bom={path: (2, 2)})
        validate_slice(kit)
        (kit/"working.3mf").replace(folder/(name+".3mf"))
        return dict(square_sizes_mm=sizes, slice=json.loads((kit/"slice-validation.json").read_text()))


def export_tile(source):
    from v9_manufacturing import openscad
    target = source.with_suffix(".stl")
    openscad(source, target, "--export-format=binstl")
    mesh = trimesh.load_mesh(target)
    # A rounded bay crossing a lap can leave duplicated vertices at float32
    # precision. Remove only triangles of zero area, then verify the sections.
    if (mesh.area_faces == 0).any():
        mesh.update_faces(mesh.area_faces > 0)
        mesh.remove_unreferenced_vertices()
        mesh.export(target)
    return target


def write_tiles(folder, levels, export, report, stem="3dpr"):
    from working_scad import tile_plate
    source, positions, gap = tile_plate(levels)
    plate = folder/(stem+".scad")
    plate.write_text(source, encoding="utf8")
    volumes = []
    for i,(spec, layers) in enumerate(levels):
        for hand in ("A","B"):
            key = (spec["level"]+"_" if i else "")+hand
            name = spec["files"][key]
            path = folder/(name+".scad")
            path.write_text(tile_source(spec, layers, hand), encoding="utf8")
            if export:
                target = export_tile(path)
                measured, report["prints"][key] = check_print(target, spec, hand, layers)
                volumes.append(trimesh.load_mesh(target).volume)
                if hand == "A":
                    levels[i] = (spec, measured)
                elif any(levels[i][1][k].symmetric_difference(measured[k]).area > .01 for k in layers):
                    raise ValueError("Mirrored tile does not register with its partner")
    if export:
        target = export_tile(plate)
        mesh = trimesh.load_mesh(target)
        pieces = mesh.split(only_watertight=False)
        if (len(pieces) != len(positions) or not all(m.is_volume for m in pieces) or
                not np.allclose(sorted(m.volume for m in pieces),sorted(volumes),atol=.01) or
                not np.allclose(mesh.bounds[:,2], [0,levels[0][0]["panel"]])):
            raise ValueError("Combined STL must contain one separate solid for every tile")
        report["combined_stl"] = dict(bodies=len(pieces),size_mm=mesh.extents.round(3).tolist(),
                                      minimum_gap_mm=gap)
    return positions


def build(folder, record, export):
    from working_scad import full_depth_beam
    from shutil import copyfile
    from v9_manufacturing import write_json, draw_view
    levels = [tile_shapes(record,i) for i in range(len(record["module"].get("levels",["full"])))]
    spec = levels[0][0]
    report = dict(meshes=export, lap_depth_mm=spec["lap_depth"], stack_mm=spec["panel"], prints={},
                  laser_target_mm=spec["laser_hole"], print_cad_mm=spec["hole"],
                  allowance_per_side_mm=spec["hole_allowance_per_side"])
    report["gauge"] = gauge_outputs(folder, record, spec, export)
    host, = selected_options(record["reference_frame"])
    if "original_beam" in record:
        host = full_depth_beam(record["original_beam"], **host)
    if spec["panel"] != host["panel_thickness"]:
        raise ValueError("Beam shoulder must match the face thickness")
    positions = write_tiles(folder, levels, export, report)
    assembly = dict(spec, beam_frame=record_id(host), supports=False, plate_positions_mm=positions,
                    bom={name:1 for name in spec["files"].values()})
    with TemporaryDirectory(dir=folder) as tmp:
        fixtures = Path(tmp)
        joiner, = selected_options(f"joiner-beam-{spec['column_gap']:g}")
        wide = dict(host,laser_runner_extension=joiner["beam"]["extension_mm"])
        report["beam_span_mm"] = assembly["beam_span_mm"] = frame_parameters(**host)["rail_length"]
        if export or "original_beam" in record:
            draw_view(fixtures,"snap_beam",wide,export)
            draw_view(fixtures,"front_plug_square",host,export)
        if "original_beam" in record:
            assembly["joiner_beam"] = "joiner_beam_3mm_gap_6mm_face"
            assembly["cap"] = "front_plug_6mm_beam"
            for src,key in (("snap_beam","joiner_beam"),("front_plug_square","cap")):
                for ext in ((".scad",".stl") if export else (".scad",)):
                    copyfile(fixtures/(src+ext),folder/(assembly[key]+ext))
        else:
            assembly["joiner_beam"] = record_id(joiner)
        report["joiner_beam"] = assembly["joiner_beam"]
        if spec.get("interface"):
            single_drawer_examples(folder,record,levels,report,assembly,host,fixtures,export)
        elif "sku" in spec:
            tall_examples(folder,record,levels,report,assembly,host,fixtures,export)
        else:
            if export:
                report.update(check_beams(folder, spec, host, fixtures))
            actual = levels[0][1]
            report["column_gap_mm"] = check_column_gap(spec, actual)
            report["trials"] = {f"{c}x{r}": trial(spec, actual, c, r) for c,r in ((1,1),(2,2),(3,3),(4,3))}
            assembly["example_2x2_per_face"] = report["trials"]["2x2"]
            standard_guide(folder,spec,actual,host,export,assembly,record)
    write_json(folder / "validation.json", report)
    write_json(folder / "assembly.json", assembly)


def drawer_sweeps(spec, x, y, frame):
    """Sweep the estimated open tub through the front and rear, up to the centre stop."""
    from manifold3d import Manifold, CrossSection
    cx = x + spec["repeat"][0]/2
    lead = frame["bank_depth"] - spec["face"]["depth_clearance"]
    depth = frame["assembled_depth"]
    for top in spec["opening_tops"]:
        if top < 0:
            continue
        support = y + top + spec["face"]["depth_lip"]
        collar, rim, body = spec["collar_height"], spec["open_rim_width"], spec["open_body_width"]
        for z in (-20,depth-lead):
            # The estimated moulded lip tapers inward at its lower edge.
            r, bevel = rim/2, spec["rim_chamfer"]
            lip = CrossSection([[(-r,-collar),(r,-collar),(r,-bevel),(r-bevel,0),
                                 (-r+bevel,0),(-r,-bevel)]]).extrude(lead+20).translate((cx,support,z))
            tub = Manifold.cube((body,spec["open_height"]-collar,lead+20)).translate((cx-body/2,support,z))
            yield lip + tub


def stack_layout(columns, rows):
    """The same placements drive assembly previews, mixed kits and fit checks."""
    result = []
    total = rows*columns[0][1][0][0]["repeat"][1]
    for i,(folder,levels) in enumerate(columns):
        count = total / levels[0][0]["repeat"][1]
        if not np.isclose(count,round(count)):
            raise ValueError("The requested stack ends partway through a drawer tile")
        for j in range(round(count)):
            n = j%len(levels)
            s, layers = levels[n]
            dx,dy = s["repeat"]
            hand = "B" if (i+j)%2 else "A"
            prefix = s["level"]+"_" if s.get("level","full") not in ("top","full") else ""
            name = s["files"][prefix + hand]
            result.append((folder/name, s, layers, hand, i*dx, j*dy))
    return result


def check_stack(layout, host, fixtures, export):
    from v9_cabinet import solid
    from collections import defaultdict
    spec = layout[0][1]
    grid, passages = [], []
    holes = defaultdict(list)
    frame = frame_parameters(**host)["frame"]
    planes = [[],[]]
    bays = Counter()
    for path,s,layers,hand,x,y in layout:
        if s["pitch"] != spec["pitch"] or s["panel"] != spec["panel"] or s["hole"] != spec["hole"]:
            raise ValueError("Incompatible beam positions or sizes")
        bays[s.get("sku","209")] += sum(t>=0 for t in s.get("opening_tops",[0,0]))
        for edge,(cx,cy) in s["receivers"].items():
            raised = edge=="right" and s.get("reverse_right")
            face = ("B" if hand=="A" else "A") if raised else hand
            holes[round(x+cx,4),round(y+cy,4)].append((face,edge,x,y,s["repeat"][1]))
        for index,side in enumerate(("A","B")):
            planes[index].append(translate(layers["lower" if hand==side else "upper"], x,y))
        if export:
            tile = solid(path.with_suffix(".stl"))
            if hand=="B":
                tile = tile.rotate((0,180,0)).translate((s["repeat"][0],0,s["panel"]))
            grid.append(tile.translate((x,y,0)))
            if "sku" in s:
                passages.extend(drawer_sweeps(s,x,y,frame))
    gap = min(a.distance(b) for plane in planes for a,b in combinations(plane,2))
    if gap < spec["seam"]-.001:
        raise ValueError("Tiles touch in the assembled stack")
    # Count from both sides of each seam. Three short tiles can meet two
    # tall tiles, so the number of joins cannot be inferred from a rectangle.
    right = max(item[4] for item in layout)
    bottom = max(y+s["repeat"][1] for _,s,_,_,x,y in layout)
    mounts = []
    for xy,seats in holes.items():
        if len(seats)==1:
            _,edge,x,y,h = seats[0]
            if {"left":x==0,"right":x==right,"top":y==0,"bottom":y+h==bottom}[edge]:
                continue
        if (sorted(v[0] for v in seats)!=["A","B"] or
                sorted(v[1] for v in seats) not in (["left","right"],["bottom","top"])):
            raise ValueError(f"Missing or doubled half-lap at {xy}")
        mounts.append(xy)
    report = dict(tiles=len(layout), drawers_per_face=dict(bays), shared_beams=len(mounts),
                  minimum_seam_mm=round(gap,4))
    if export:
        report.update(check_installed(grid,mounts,spec,host,fixtures,passages))
    return report


def mixed_kit(folder,record,layout):
    import json
    import shutil
    from presentation.print_kit import generate,validate_slice
    from working_scad import tile_name
    with TemporaryDirectory(dir=folder) as tmp:
        kit = Path(tmp)
        counts = Counter()
        for path,s,_,hand,_,_ in layout:
            target = kit/(tile_name(s,hand)+".stl")
            if target not in counts:
                shutil.copyfile(path.with_suffix(".stl"),target)
            counts[target] += 1
        generate(kit,dict(record,product_name="Mixed drawer tiles, one face"),
                 bom={p:(n,2) for p,n in counts.items()})
        validate_slice(kit)
        (kit/"working.3mf").replace(folder/"working_mixed.3mf")
        return json.loads((kit/"slice-validation.json").read_text())


def stack_preview(folder,name,layout):
    from working_scad import tile_name
    from matplotlib.figure import Figure
    from matplotlib.patches import Polygon as Patch
    ink, teal, paper = "#203639", "#00B1B7", "#FAF9F5"
    colours = {"A":teal,"B":ink}
    imports, lines = {}, []
    transition = any(s.get("interface")=="transition" for _,s,*_ in layout)
    stacked = any(s.get("reverse_right") for _,s,*_ in layout)
    fig = Figure(figsize=(10 if transition else 8,10 if stacked else 6.5),dpi=150,facecolor=paper)
    ax = fig.add_axes([.045,.12,.91,.76])
    ax.set_aspect("equal")
    ax.axis("off")
    for path,s,layers,hand,x,y in sorted(layout,key=lambda v:v[3],reverse=True):
        prefix = "" if path.parent==folder else f"../{path.parent.name}/"
        source = prefix + ("3dpr_alt.scad" if s.get("reverse_right") else "3dpr.scad")
        imports[source] = f"use <{source}>"
        dx,dy = s["repeat"]
        pose = f"translate([{x:g},{y:g},0])"
        if hand=="B":
            pose = f'translate([{x+dx:g},{y:g},{s["panel"]:g}]) rotate([0,180,0])'
        lines.append(f'color("{colours[hand]}") {pose} {tile_name(s,hand)}();')
        shape = translate(layers["lower"].union(layers["upper"]),x,y)
        colour = colours[hand] if not s.get("reverse_right") else "#CF621E"
        ax.add_patch(Patch(shape.exterior.coords,facecolor=colour,edgecolor=ink,lw=.35))
        for ring in shape.interiors:
            ax.add_patch(Patch(ring.coords,facecolor=paper,edgecolor=ink,lw=.35))
        sku = s.get("sku","209")
        if y==0:
            title = {"transition":"214 transition","regular":"214 regular"}.get(s.get("interface"),sku)
            ax.text(x+dx/2,-28 if stacked else -9,title,ha="center",weight="bold",size=12,color=ink)
        label = hand if s.get("level","full")=="full" else s["level"].title()+" "+hand
        if s.get("reverse_right"):
            label = "Alt "+label
        ax.text(x+dx/2,y+(dy/2 if s.get("interface")=="regular" else 21),label,
                ha="center",va="center",weight="bold",color=ink,size=10)
    (folder/(name+".scad")).write_text("\n".join([*imports.values(),*lines,""]), encoding="utf8")
    if stacked:
        ax.update_datalim([(0,-32)])
    ax.autoscale_view()
    ax.invert_yaxis()
    fig.text(.5,.93,"Systempak    /    Assembled face",ha="center",color=ink,weight="bold",size=18)
    note = ("Orange pieces need supports. Match their raised tabs to the regular frames on the right." if stacked
            else "Turn A over left to right. Lay A on B with all long tabs at the top left.")
    fig.text(.5,.057,note,
             ha="center",color=ink,size=11)
    fig.savefig(folder/(name+".png"))


def tile_hardware(assembly, export):
    if assembly["panel"] == 6:
        ext = "stl" if export else "scad"
        return ("Fit a 197 mm beam for 6 mm faces directly through the two 3 mm tabs. "
                "Reuse the original beams or print the wider 3 mm gap beam supplied here. "
                "Use a 6 mm beam cap at each end. Omit the spacers.",
                f'[197 mm beam]({assembly["joiner_beam"]}.{ext}) · [6 mm beam cap]({assembly["cap"]}.{ext})')
    return ("Use the 203 mm V9 beam for a 3 mm gap with a standard printed-face cap at each end.",
            f'[3 mm gap beam](../{assembly["joiner_beam"]}/3dpr.stl) · [Caps](../{assembly["beam_frame"]}/README.md)')


def alternate_parts(folder,record,report,export):
    """After 213 mm only the left grid has changed hand. Reverse two right tabs."""
    import json
    from presentation.print_kit import generate,validate_slice
    cfg = record["module"]
    files = {key:name.replace("3dpr_", "3dpr_alt_") for key,name in cfg["files"].items()
             if not key.startswith("base_")}
    alt = dict(record, module=dict(cfg,reverse_right=True,files=files),
               product_name=record["product_name"]+" alternate tabs",raised_tabs=True)
    levels = [tile_shapes(alt,i) for i in range(2)]
    info = dict(prints={},supports=True)
    write_tiles(folder,levels,export,info,"3dpr_alt")
    if export:
        with TemporaryDirectory(dir=folder) as tmp:
            kit = Path(tmp)
            generate(kit,alt,bom={folder/(name+".stl"):(1,2) for name in files.values()})
            validate_slice(kit)
            (kit/"working.3mf").replace(folder/"working_alt.3mf")
            info["slice"] = json.loads((kit/"slice-validation.json").read_text())
    report["alternate"] = info
    return levels


def single_drawer_examples(folder,record,levels,report,assembly,host,fixtures,export):
    from working_scad import tile_name
    spec = levels[0][0]
    hardware,links = tile_hardware(assembly,export)
    col = (folder,levels)
    report["column_gap_mm"] = check_column_gap(spec,levels[0][1])
    regular = spec["interface"]=="regular"
    ext = "stl" if export else "scad"
    if regular:
        layout = stack_layout([col,col],2)
        report["same_size"] = check_stack(layout,host,fixtures,export)
        stack_preview(folder,"example",layout)
        detail = f"""Use these tiles for an all-214 array and for the regular side of a transition. Each A or B is one complete drawer frame. A pair makes two openings. Print two pairs for the 2 × 2 example, with four shared beams per face pair.

Alternate A and B both across and down. The pitch is {spec['repeat'][0]:g} mm across and {spec['repeat'][1]:g} mm down. When a 209 or 213 column is on the left, insert a 214 transition column first."""
        images = "![Regular 214 array](example.png)"
        links += " · [Assembly](example.scad)"
    else:
        # Build the entire interface, not a row of identical transition tiles.
        partners = {}
        for other in selected_options(record["variant"])[:-1]:
            partners[other["variant"].removesuffix("-6mm")] = (folder.parent/record_id(other), [tile_shapes(other)])
        short,medium,tall = (partners[key] for key in ("tile-209","tile-213","tile-214-only"))
        layout = stack_layout([short,medium,col,tall],3)
        report["mixed"] = check_stack(layout,host,fixtures,export)
        stack_preview(folder,"example_mixed",layout)
        if export:
            report["mixed_slice"] = mixed_kit(folder,record,layout)
        alt = alternate_parts(folder,record,report,export)
        assembly["alternate_files"] = alt[0][0]["files"]
        assembly["alternate_supports"] = True
        assembly["right_pitch_mm"] = tall[1][0][0]["repeat"][1]
        # Test a direct 209 neighbour, the second block and another regular column.
        repeated = (folder, levels+alt+levels[2:])
        stacked = stack_layout([short,repeated,tall,tall],6)
        report["stacked"] = check_stack(stacked,host,fixtures,export)
        stack_preview(folder,"example_stacked",stacked)
        images = "![Mixed face](example_mixed.png)\n\n![Two transition blocks](example_stacked.png)"
        links += (f" · [Regular 214](../{tall[0].name}/README.md) · [Mixed assembly](example_mixed.scad)"
                  f" · [Stacked assembly](example_stacked.scad) · [Alternate tabs](3dpr_alt.{ext})")
        if export:
            links += " · [Mixed print](working_mixed.3mf) · [Supported alternate pieces](working_alt.3mf)"
        detail = f"""Place one transition column between the 209 or 213 grid on the left and the regular 214 frames on the right. Three 71 mm pieces make two open 214 bays. The right-hand tabs mate with two 106.5 mm frames. The base has no right-hand beam hole. The regular frames lock to each other there.

First 213 mm block, as shown in example_mixed.png
1. With B at the top of the neighbouring small column, fit top A, middle B, base A.
2. Fit regular B above regular A on the right. Add regular columns in checkerboard order.
3. If the small column starts with A, swap every A and B in these instructions.

The main plate contains both hands of each piece. Use one top, middle and base per transition block. The mixed print contains one face with six 209s, three 213s, two transition 214s and two regular 214s. It needs {report['mixed']['shared_beams']} internal beams between the two faces.

For a second 213 mm block below the first, the left side changes hand while the right side repeats. Use alternate top B, alternate middle A and the ordinary base B below the illustrated first block. Keep regular B above regular A on the right. Repeat the two blocks in turn. Print the alternate top and middle pieces with supports under the raised tabs using working_alt.3mf. Remove supports before fitting. Dry fit all laps before inserting beams."""
    instructions = f"""Systempak 214, {spec['panel']:g} mm face with {spec['lap_depth']:g} mm tabs. Print 3dpr.stl or working.3mf flat with supports off. Use a 0.20 mm first layer and 0.10 mm layers. Keep the wide lips upwards. Turn A over left to right, leave B flat and align the long tongues at the top left.

{detail}

Use matching front and rear faces in the same through-view. {hardware} Leave perimeter seats open. Check a pair of square_fit_gauge strips with the beam and test one open tub before printing multiples. The {spec['hole']:g} mm CAD square targets {spec['laser_hole']:g} mm after printing.
"""
    assembly["example_per_face"] = dict(Counter(tile_name(s,h) for _,s,_,h,_,_ in layout))
    if export:
        from v9_manufacturing import openscad
        with TemporaryDirectory(dir=folder) as tmp:
            for source in folder.glob("example*.scad"):
                path = Path(tmp)/(source.stem+".stl")
                openscad(source,path,"--export-format=binstl")
                mesh = trimesh.load_mesh(path)
                if not mesh.is_volume or not np.allclose(mesh.bounds[:,2],[0,spec["panel"]]):
                    raise ValueError(f"Invalid assembly in {source.name}")
                report[source.stem+"_closed"] = True
    files = list(spec["files"].values())+list(assembly.get("alternate_files",{}).values())
    singles = " · ".join(f"[{f}]({f}.{ext})" for f in files)
    main = "[Source](3dpr.scad) · [Checks](validation.json)"
    if export:
        main = "[Complete STL](3dpr.stl) · [Print plate](working.3mf) · [Gauge](square_fit_gauge.3mf) · "+main
    (folder/"printing.txt").write_text(instructions,encoding="utf8")
    (folder/"README.md").write_text(f"# {record['product_name']}\n\n{main}\n\n{links}\n\n{images}\n\n"
        f"{instructions}\n## Individual pieces\n\n{singles}\n", encoding="utf8")


def tall_examples(folder,record,levels,report,assembly,host,fixtures,export):
    from working_scad import tile_name
    spec = levels[0][0]
    sku = spec["sku"]
    rows = 3 if sku=="214" else 2
    columns = []
    for partner in selected_options(record["variant"])[:-1]:
        columns.append((folder.parent/record_id(partner),[tile_shapes(partner)]))
    columns.append((folder,levels))
    same = stack_layout([(folder,levels)]*2,rows)
    mixed = stack_layout(columns,rows)
    report["column_gap_mm"] = check_column_gap(spec,levels[0][1])
    report["same_size"] = check_stack(same,host,fixtures,export)
    report["mixed"] = check_stack(mixed,host,fixtures,export)
    if export:
        report["mixed_slice"] = mixed_kit(folder,record,mixed)
    assembly["mixed_per_face"] = dict(Counter(tile_name(s,h) for _,s,_,h,_,_ in mixed))
    assembly["opening_tops_by_tile_mm"] = {s["level"]:s["opening_tops"] for s,_ in levels}
    stack_preview(folder,"example",same)
    stack_preview(folder,"example_mixed",mixed)
    if sku=="214":
        layout = ("Each column uses a top, middle and base, in that order. The middle crossbar separates two 214 drawers. "
                  "Build the first column with top A, middle B and base A. Use top B, middle A and base B beside it. "
                  "Swap A and B again if you stack another set directly below. The six pieces make two columns of two drawers.")
        example = "six 209s, three 213s and two 214s"
    else:
        layout = ("One 213 drawer spans two 209 rows. The two pieces make one pair. "
                  "Print the set twice for the four 213s shown in example.png.")
        example = "four 209s and two 213s"
    hardware,hardware_links = tile_hardware(assembly,export)
    instructions = f"""Use 3dpr.stl or working.3mf for one complete Systempak {sku} set with a {spec['panel']:g} mm face. Both include every regular and mirrored piece once. Print flat as arranged with supports off, a 0.20 mm first layer and 0.10 mm layers. Each half-lap is {spec['lap_depth']:g} mm thick.

{layout}

Turn A pieces over left to right. Leave B pieces flat. The long tabs must now be at the top left. Lay A over B and alternate across and down. The tile repeats every {spec['repeat'][0]:g} mm across and {spec['repeat'][1]:g} mm down. Each drawer spans {spec['span']} rows on the {spec['pitch'][1]:g} mm grid.

Use working_mixed.3mf for one face with {example}. Repeat for the rear face and align both grids in the same through-view. {hardware} The mixed layout has {report['mixed']['shared_beams']} internal beams. Leave perimeter seats open for this interior trial.

Use the open tubs without lids. The estimated {spec['open_height']:g} mm open body has a {spec['collar_height']:g} mm rim. Test a physical drawer before printing multiples. Check two stacked square_fit_gauge strips with the intended beam. The {spec['hole']:g} mm CAD squares target {spec['laser_hole']:g} mm after printing. Leave slicer XY hole compensation at zero.
"""
    (folder/"printing.txt").write_text(instructions,encoding="utf8")
    links = "[Complete SCAD](3dpr.scad) · [Assembly](example.scad) · [Mixed assembly](example_mixed.scad)"
    if export:
        links = ("[Complete STL](3dpr.stl) · [Print set](working.3mf) · [Mixed face](working_mixed.3mf) · "
                 "[Test strips](square_fit_gauge.3mf)\n\n"+links)
    for name in spec["files"].values():
        links += f"\n\n[{name}.scad]({name}.scad)"
        if export:
            links += f" · [{name}.stl]({name}.stl)"
    (folder/"README.md").write_text(f"# {record['product_name']}\n\n{links}\n\n"
        "![Same size](example.png)\n\n![Mixed face](example_mixed.png)\n\n"+instructions+
        f"\n{hardware_links} · [Geometry checks](validation.json)\n",encoding="utf8")


def standard_guide(folder,spec,layers,host,export,assembly,record):
    hardware,hardware_links = tile_hardware(assembly,export)
    lines = [f"use <{name}.scad>" for name in spec["files"].values()]
    for hand, x, y in placements(spec, 2, 2):
        if hand == "A":
            lines.append(f'color("#00B1B7") translate([{x:g},{y:g},0]) tile_209_a();')
        else:
            lines.append(f'color("#253638") translate([{x+spec["repeat"][0]:g},{y:g},{spec["panel"]:g}]) '
                         'rotate([0,180,0]) tile_209_b();')
    (folder / "example_2x2.scad").write_text("\n".join(lines)+"\n")
    diagram(folder, spec, layers)
    instructions = f"""Print 3dpr.stl for both A and B together, flat as supplied, supports off. For individual reprints use 3dpr_a.stl or 3dpr_b.stl. Each has all four tabs on the bed. Use a 0.20 mm first layer and 0.10 mm layers so the ledge ends exactly at {spec["lap_depth"]:.2f} mm.

The finished square target is {spec["laser_hole"]:.2f} mm across the flats, matching the laser drawing. Both tile files use {spec["hole"]:.2f} mm squares with a trial allowance of {spec["hole_allowance_per_side"]:.2f} mm per side. Leave slicer XY hole compensation at zero.

Print {spec["gauge_file"]}.3mf first with the same filament. It contains two {spec["lap_depth"]:g} mm strips. Labels show CAD widths in mm. Compare each cooled opening with the laser-cut square in both directions. Stack matching sizes and try the same beam. If another size matches better, set printed_tile.hole_allowance_per_side in v9_profile.yaml to (matching label − {spec["laser_hole"]:.2f}) / 2 and rebuild with python action_make_all.py --part {record["variant"]}.

1. Keep the wide drawer lips at the top. Turn A over left to right so its bed face is towards you. Leave B bed face down. Both long tongues now point up at the left.
2. Arrange B tiles first on one set of checkerboard squares. Lower the A tiles into the gaps, overlapping the exposed B tabs. Alternate A B across the first row and B A across the next. Repeat every {spec["repeat"][0]:g} mm across and {spec["repeat"][1]:g} mm down. The {spec["column_gap"]:g} mm between openings includes the {spec["seam"]:g} mm seam.
3. Align each pair of square holes. {hardware} Keep the front and rear grids aligned when looking through both faces.

Try one pair side by side and then stacked before latching. Two pairs make a 2 × 2 tile trial with eight drawer bays and four internal joins per face. Leave the outer half-seats open. This is an interior trial only."""
    (folder / "printing.txt").write_text(instructions+"\n", encoding="utf8")
    links = "[Pair source](3dpr.scad) · [A source](3dpr_a.scad) · [B source](3dpr_b.scad) · [2 × 2 assembly](example_2x2.scad) · [Gauge source](square_fit_gauge.scad)"
    if export:
        links = ("[Test strips](square_fit_gauge.3mf) · [Strip STL](square_fit_gauge.stl) · "
                 "[Print one pair](working.3mf) · [Pair STL](3dpr.stl) · [A STL](3dpr_a.stl) · [B STL](3dpr_b.stl)\n\n" + links)
    (folder / "README.md").write_text(
        f"# {record['product_name']}\n\n" + links + "\n\n![A and B tile assembly](example_2x2.png)\n\n"
        + instructions + f"\n\n{hardware_links} · [Geometry checks](validation.json)\n",
        encoding="utf8")


def diagram(folder, spec, layers):
    from matplotlib.figure import Figure
    from matplotlib.patches import Polygon as Patch
    from shapely.affinity import scale
    ink, teal, yellow, paper = "#203639", "#00B1B7", "#FEC601", "#FAF9F5"
    fig = Figure(figsize=(11, 6.7), dpi=150, facecolor=paper)
    fig.text(.05,.92,"Systempak 209    /    Support-free tile pair", color=ink, weight="bold", size=19)
    fig.text(.05,.861,f"One wide by two tall    •    {spec['column_gap']:g} mm between columns    •    Two {spec['lap_depth']:g} mm tabs at each beam", color=ink, size=12)
    def axes(bounds, xlim, ylim):
        ax = fig.add_axes(bounds)
        ax.set_aspect("equal")
        ax.set_xlim(*xlim)
        ax.set_ylim(*ylim)
        ax.axis("off")
        return ax
    def fill(ax, shape, colour):
        for part in get_parts(shape):
            if part.geom_type == "Polygon":
                ax.add_patch(Patch(part.exterior.coords, facecolor=colour, edgecolor=ink, lw=.35))
                for ring in part.interiors:
                    ax.add_patch(Patch(ring.coords, facecolor=paper, edgecolor=ink, lw=.35))
    dx,dy = spec["repeat"]
    fig.text(.05,.753,"1    Print both flat",size=14,weight="bold",color=ink)
    ax = axes([.035,.268,.45,.425], (-11,218), (92,-23))
    for hand, shift, colour in (("A",0,teal),("B",117,ink)):
        for name, tint in (("lower",yellow),("upper",colour)):
            shape = layers[name]
            if hand == "A":
                shape = scale(shape, xfact=-1, origin=(dx/2, 0))
            fill(ax, translate(shape,shift,0), tint)
        ax.text(shift+dx/2,82,hand,ha="center",va="center",weight="bold",size=13,color=ink)
    fig.text(.05,.208,"All yellow tabs touch the print bed.", color=ink, size=11, weight="bold")
    fig.text(.05,.15,"Turn A over left to right. Leave B flat.",color=ink,size=10.5)
    fig.text(.05,.103,"Both long tongues should now be at the top left.",color=ink,size=10.5)
    fig.text(.53,.753,"2    Lay A over B",size=14,weight="bold",color=ink)
    ax = axes([.506,.25,.45,.46],(-13,194),(147,-22))
    for hand,x,y in sorted(placements(spec,2,2), reverse=True):
        fill(ax, translate(layers["lower"],x,y), teal if hand=="A" else ink)
        ax.text(x+dx/2,y+22,hand,color=ink,weight="bold",ha="center",va="center",size=10)
    for side,u,v in (("right",0,0),("right",0,dy),("bottom",0,0),("bottom",dx,0)):
        x,y = spec["receivers"][side]
        ax.scatter(x+u,y+v,s=52,color=yellow,edgecolor=ink,lw=.7)
    fig.text(.53,.208,"Yellow dots mark the four shared beams.",size=11,weight="bold",color=ink)
    fig.text(.53,.15,"Fit a beam through each pair of square holes.",size=10.5,color=ink)
    fig.text(.53,.103,f"Repeat every {dx:g} mm across and {dy:g} mm down.",size=10.5,color=ink)
    fig.savefig(folder/"example_2x2.png")
