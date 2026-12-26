"""Manufacture the one-sheet alternative from the production 2×7 laser drawing."""

import ezdxf
import numpy as np
import trimesh
from shapely.affinity import scale, translate
from shapely.geometry import Polygon, box

import working_scad as cad
from working_scad_container_cutout import array_laser_gaps

NAME = "array_face_laser"
SIDE_CLEARANCE = 0.2
RUNNER_CLEARANCE = 0.2


def read_loops(path):
    doc = ezdxf.readfile(path)
    if doc.units != 4:
        raise ValueError(f"{path.name} must use millimetres")
    audit = doc.audit()
    if audit.has_errors or audit.fixes:
        raise ValueError(f"Invalid DXF in {path.name}")
    loops = []
    for e in doc.modelspace():
        if (
            e.dxftype() != "LWPOLYLINE"
            or not e.closed
            or e.dxf.layer != "CUT"
            or any(b for (b,) in e.get_points("b"))
        ):
            raise ValueError(f"Expected closed straight-sided cut contours in {path.name}")
        loops.append(Polygon(e.get_points("xy")))
    return sorted(loops, key=lambda p: p.area, reverse=True)


def match_contours(expected, actual):
    if len(actual) != len(expected):
        raise ValueError(f"Expected {len(expected)} contours, found {len(actual)}")

    # STL rounding can push identical row centres to opposite sides of a
    # rounding boundary. Pair by nearest centre, then check every outline.
    from shapely import STRtree
    centres = STRtree([p.centroid for p in actual])
    indices = centres.nearest([p.centroid for p in expected])
    if len(set(indices)) != len(expected):
        raise ValueError("Laser contours do not match one-to-one")
    error = max(a.boundary.hausdorff_distance(actual[i].boundary)
                for a,i in zip(expected,indices))
    if error > 0.0011:
        raise ValueError(f"Laser contours differ by {error:g} mm")
    return error


def mesh_loops(path, thickness):
    from v9_cabinet import solid

    mesh = trimesh.load_mesh(path)
    if (
        not mesh.is_volume
        or mesh.body_count != 1
        or not np.allclose(mesh.bounds[:, 2], [0, thickness], atol=0.001)
    ):
        raise ValueError(f"{path.name} must be one closed sheet at the specified thickness")
    return sorted(
        (Polygon(ring) for ring in solid(path).slice(thickness / 2).to_polygons()),
        key=lambda p: p.area,
        reverse=True,
    )


def export_face(folder, host_folder, cfg, p, export, parts):
    from v9_cabinet import array_grid
    from v9_manufacturing import openscad, write_json, laser_cap_outputs

    units, _, strips = array_grid(cfg, p)
    if "laser_cap" in p:
        laser_cap_outputs(folder, host_folder, p, export, len(units))
    q = p["frame"]
    thickness = q["plate_thickness"]
    host_outer, *openings = read_loops(host_folder / "front_laser_2d.dxf")
    per_frame = p["column"] * p["row"] + len(p["frame_mounts"]) + len(q["corner_holes"])
    if len(openings) != per_frame or not all(host_outer.contains(o) for o in openings):
        raise ValueError("The host laser sheet does not contain the expected drawer and mounting contours")
    outline = cad.array_laser_outline(p, cfg, SIDE_CLEARANCE)
    holes = [translate(h, x, y) for x, y in units for h in openings]
    gaps = list(array_laser_gaps(p, cfg, units, strips, RUNNER_CLEARANCE))
    for mat in strips:
        x, y = mat[:2, 3]
        end = box(x, y, x + cfg["runner_width_mm"], y + cfg["runner_mm"])
        if not any(
            slot.contains(end) and slot.boundary.distance(end) >= RUNNER_CLEARANCE - 0.001 for slot in gaps
        ):
            raise ValueError("A runner end does not clear the laser sheet")
    expected = [outline, *holes, *gaps]
    profile = Polygon(outline.exterior.coords, [h.exterior.coords for h in holes + gaps])
    if not profile.is_valid:
        raise ValueError("Overlapping laser cuts or a cut crosses the sheet perimeter")

    drawing = folder / (NAME + ".dxf")
    doc = ezdxf.new("R2010", units=4)
    doc.layers.new("CUT", dxfattribs={"color": 1})
    for loop in expected:
        doc.modelspace().add_lwpolyline(
            list(loop.exterior.coords)[:-1], close=True, dxfattribs={"layer": "CUT"}
        )
    doc.saveas(drawing)
    contours = read_loops(drawing)
    match_contours(expected, contours)
    source = folder / (NAME + ".scad")
    source.write_text(cad.array_laser_solid(drawing.name, thickness))
    if export:
        mesh = source.with_suffix(".stl")
        openscad(source, mesh, "--export-format=binstl")
        error = match_contours(contours, mesh_loops(mesh, thickness))
        # Independently compare the 351 assembled features with the physical single-module laser mesh.
        host_holes = mesh_loops(host_folder / "front_laser.stl", thickness)[1:]
        match_contours([translate(h, x, y) for x, y in units for h in host_holes], holes)
        if (
            abs(trimesh.load_mesh(mesh).volume - profile.area * thickness)
            > profile.length * 0.0011 * thickness
        ):
            raise ValueError("The manufactured STL is not a constant-thickness extrusion of the cut path")
        from v9_cabinet import solid
        from shapely.geometry import Point

        centres = [(m["x"], m["hole_y"]) for m in p["frame_mounts"]]

        def receivers(loops):
            return [ring for ring in loops if any(ring.contains(Point(x, y)) for x, y in centres)]

        expected_receivers = receivers(openings)
        if len(expected_receivers) != len(centres):
            raise ValueError("A module beam receiver is missing")
        for face in ("front", "back"):
            rings = [
                Polygon(r) for r in solid(host_folder / (face + ".stl")).slice(thickness / 2).to_polygons()
            ]
            rings = sorted(rings, key=lambda r: r.area, reverse=True)[1:]
            if face == "back":
                rings = [scale(r, xfact=-1, origin=(0, 0)) for r in rings]
            match_contours(expected_receivers, receivers(rings))
        report = dict(
            size_mm=[round(outline.bounds[2] * 2, 3), round(outline.bounds[3] * 2, 3), thickness],
            connected_sheets=1,
            drawer_openings=len(units) * p["row"] * p["column"],
            beam_receivers=len(units) * len(p["frame_mounts"]),
            corner_holes=len(units) * len(q["corner_holes"]),
            tier_slots=len(gaps),
            runner_ends_checked=len(strips),
            rail_edge_clearance_mm=RUNNER_CLEARANCE,
            trim_per_side_mm=SIDE_CLEARANCE,
            tier_gap_mm=cfg["runner_mm"],
            closed_cut_paths=len(contours),
            max_stl_dxf_error_mm=round(error, 6),
        )
        report.update(installed_fit(mesh, folder, parts, q))
        write_json(folder / (NAME + "_fit.json"), report)


def installed_fit(path, folder, parts, frame):
    from v9_cabinet import solid

    sheet = solid(path)
    # The module reference also contains the old faces. Their cut contours were compared above.
    names = {piece.name for piece in parts if piece.name != "array_unit"}
    models = {name: solid(folder / (name + ".stl")) for name in names}
    objects = [(v.name, models[v.name].transform(v.matrix[:3])) for v in parts if v.name in models]
    sides = sorted(obj.bounding_box() for name, obj in objects if name == "side")
    caps = sorted((obj.bounding_box() for name, obj in objects if name == "cap"), key=lambda b: b[1])
    bb = sheet.bounding_box()
    fit = {}
    if sides and caps:
        gaps = [bb[0] - sides[0][3], sides[1][0] - bb[3], bb[1] - caps[0][4], caps[1][1] - bb[4]]
        if min(gaps) < -0.001 or min(gaps[:2]) < SIDE_CLEARANCE - 0.001:
            raise ValueError(f"Laser sheet does not fit the wrapper: {gaps}")
        fit["wrapper_clearance_mm"] = dict(zip(("left", "right", "top", "bottom"), np.round(gaps, 3) + 0.0))
    for face, z in [("front", 0), ("rear", frame["assembled_depth"] - frame["plate_thickness"])]:
        panel = sheet.translate((0, 0, z))
        bounds = np.array(panel.bounding_box())
        maximum = 0.0
        for name, obj in objects:
            other = np.array(obj.bounding_box())
            if np.all(np.minimum(bounds[3:], other[3:]) - np.maximum(bounds[:3], other[:3]) > 0.001):
                overlap = abs((panel ^ obj).volume())
                if overlap > 0.025:
                    raise ValueError(f"{face} laser sheet intersects {name} by {overlap:g} mm³")
                maximum = max(maximum, overlap)
        fit[face + "_hardware_intersection_mm3"] = round(maximum, 6)
    return fit


def guide(cfg, p, export):
    from presentation.catalogue import laser_cap_note
    t = p["frame"]["plate_thickness"]
    xmin, ymin, xmax, ymax = cad.array_laser_outline(p, cfg, SIDE_CLEARANCE).bounds
    links = "[Laser DXF](array_face_laser.dxf)"
    if export:
        links += (
            f" · [{t:g} mm STL](array_face_laser.stl) · [Faceplate fit report](array_face_laser_fit.json)"
        )
        if "laser_cap" in p:
            cap = p["laser_cap"]
            count = cap["count"] * cfg["units_across"] * cfg["units_high"]
            links += "\n\n" + laser_cap_note(dict(cap, count=count), markdown=True)
    return (
        "## One-piece laser faceplate\n\n" + links + "\n\n"
        f"Each face is **{xmax-xmin:g} × {ymax-ymin:g} × {t:g} mm**. Cut one face from measured {t:g} mm sheet, or cut two for a double-sided cabinet. "
        "Use the DXF at 1:1 in millimetres and apply your machine’s kerf compensation once. "
        "The stepped drawer openings, square stops and beam receivers follow the nine-module layout. "
        "The slots across the tier seams clear the aluminium runners. Keep the same top edge up and "
        "register both sheets in the same left/right orientation when viewed from the front of the cabinet. "
        f"The middle beam receivers are offset. The face has {SIDE_CLEARANCE:g} mm fitting clearance at each plywood side. "
        "The square catches retain the pot rim near the end of a level pull. Dry-fit a pot and the sheet before fastening the surround."
    )
