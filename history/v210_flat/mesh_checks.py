"""Geometry and fit checks shared by beam, panel and planner exports."""
from itertools import combinations

import ezdxf
import manifold3d as m3d
import numpy as np
import trimesh
from shapely.geometry import Polygon, box

import working_scad as drawing
from working_scad import frame_parameters, beam_to_frame


def solid(path):
    mesh = trimesh.load_mesh(path)
    obj = m3d.Manifold(m3d.Mesh(mesh.vertices.astype("float32"), mesh.faces.astype("uint32")))
    if obj.is_empty() or obj.status() != m3d.Error.NoError:
        raise ValueError(f"Invalid manufactured mesh: {path}")
    return obj


def section(mesh, z):
    result = mesh.section(plane_origin=[0,0,z], plane_normal=[0,0,1])
    shape = Polygon()
    if result is not None:
        for loop in result.discrete:
            shape = shape.symmetric_difference(Polygon(loop[:,:2]))
    return shape


def external_part(mesh,p,mount,kind,rear):
    part=mesh.copy()
    part.apply_transform(trimesh.transformations.euler_matrix(
        *np.radians(drawing.external_part_rotation(p,kind,rear))))
    extension=(p['front_plug']['outer_y']-p['panel_thickness'] if kind=='snap_beam'
               else p['screw']['flange_size'][2])
    part.apply_translation([mount['x'],mount['hole_y'],
        p['frame']['assembled_depth']+extension if rear else -extension])
    return part


def check_installed(grid, mounts, spec, host, fixtures, passages=(), beam_file=None):
    from manifold3d import Manifold, Mesh
    p = frame_parameters(**host)
    depth = p["frame"]["assembled_depth"]
    beam = solid(beam_file or fixtures / "snap_beam.stl")
    cap = trimesh.load_mesh(fixtures / "front_plug_square.stl")
    tile_overlap = max(abs((a ^ b).volume()) for a,b in combinations(grid, 2))
    if tile_overlap > .001:
        raise ValueError("Assembled panels overlap")
    bank = grid + [tile.translate((0,0,depth-spec["panel"])) for tile in grid]
    worst = 0
    checks = 0
    hardware = []
    for x, y in mounts:
        mount = dict(x=x, hole_y=y)
        installed = beam.transform(np.array(beam_to_frame(p, mount, "snap_beam"))[:3])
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
