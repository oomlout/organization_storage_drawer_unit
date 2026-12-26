"""The active V9 and V10 manufacturing catalogue. Dimensions in mm, grids per face."""
from copy import deepcopy
from pathlib import Path

import yaml
from oomp_populate_helper import build_oomp_id, write_extras

PROFILE = Path(__file__).with_name("v9_profile.yaml")
CONTAINER = "packaging_takeaway_container_rectangle_100_ml_capacity_109_mm_width_86_mm_height_29_mm_depth_tamper_evident_systempak_209"
# Layout keys are command-line selectors. Give each additional family unique keys.
TRAYS = {
    "systempak_209_100_ml": {
        "name": "Systempak 209", "capacity_ml": 100, "container": CONTAINER,
        "short": "rectangle_100_ml_tamper_evident_systempak_209",
        "dimensions_mm": {"across": 86, "height": 26, "depth": 109},
        "layouts": {
            "1x1": {"grid": (1, 1), "mounts": "top_braces"},
            "2x2": {"grid": (2, 2), "mounts": "top_braces"},
            "2x7": {"grid": (2, 7), "mounts": "four_corner_replacements", "featured": True},
        },
    },
}
JOINER = "joiners"
CLIP_STRIP = "front-clip-strip"
WIDE_CLIP_STRIP = "front-clip-strip-wide"
LASER_CAPS = "laser-caps"
LASER_ARRAYS = "laser-arrays"
JOINER_BEAMS = "joiner-beams"
STAGGERED = ("v10","v10-3mm","v10-6mm","v10-plugs","v10-panels")
LASER_CAP = "front_plug_square_laser_3mm"
BEAM_ADAPTERS = "cabinet-beam-adapters"
PLYWOOD_JOINT = "plywood-joint"
JOINT_PLATE_MM = 3.0
JOINER_REFERENCE = "2x2"
CABINET = "cabinet-3x3"
ARRAY = "array-3x3"
ARRAY_DESIGN = dict(host="2x7", units_across=3, units_high=3, runner_mm=2, runner_width_mm=15)
CABINET_DESIGN = dict(ARRAY_DESIGN, plywood_mm=12, cap_overhang_mm=0, side_gap_mm=0, top_gap_mm=0.6)


def get_current_options():
    profile = yaml.safe_load(PROFILE.read_text(encoding="utf-8"))
    common = dict(style="ai_version_9", version=9, taxonomy_1="oobb",
                  taxonomy_2="organization", taxonomy_3="storage", taxonomy_4="drawer_unit")
    parts = []
    hosts = []
    for family, tray in TRAYS.items():
        for variant, layout in tray["layouts"].items():
            cols, rows = layout["grid"]
            if layout["mounts"] not in {"top_braces", "four_corner_replacements"}:
                raise ValueError(f"Unknown mount layout for {variant}")
            compact = layout["mounts"] == "top_braces"
            frame = dict(deepcopy(profile["components"]), **common, variant=variant,
                         container=tray["container"], container_short=tray["short"],
                         taxonomy_5=family, taxonomy_6=f"{cols}_column", taxonomy_7=f"{rows}_row",
                         taxonomy_8="v9", column=cols, row=rows, part_role="frame", drawer_sides=2,
                         drawer_count=2*cols*rows, drawer_capacity_ml=tray["capacity_ml"],
                         tray_name=tray["name"], featured=layout.get("featured", False),
                         record_type="printed_drawer_unit", product_name=f"V9 {cols}x{rows} {tray['name']} drawer unit",
                         frame_definition=dict(profile["face"], face_edge_y=20 if compact else 2),
                         container_dimensions_mm=deepcopy(tray["dimensions_mm"]), frame_mount_layout=layout["mounts"],
                         snap_beam_count=(cols+1)*rows-(2 if compact else 4),
                         screw_beam_count=cols+3 if compact else 4)
            if compact:
                frame["face_stop_profile"] = "inside_flat"
            if family == "systempak_209_100_ml":
                hosts.append(variant)
                if frame["snap_beam_count"] and frame["panel_thickness"] == profile["laser_cap"]["panel_thickness"]:
                    frame["laser_cap"] = dict(profile["laser_cap"], component=LASER_CAP,
                                              kit="working_caps_laser_3mm.3mf", count=2*frame["snap_beam_count"])
            parts.append(frame)
    selectors = [p["variant"] for p in parts] + [JOINER, PLYWOOD_JOINT, ARRAY, CABINET, CLIP_STRIP, WIDE_CLIP_STRIP, LASER_CAPS, BEAM_ADAPTERS]
    if len(set(selectors)) != len(selectors) or len({record_id(p) for p in parts}) != len(parts):
        raise ValueError("Each layout needs a unique selector and a unique catalogue ID")
    ref = next(p for p in parts if p["variant"] == JOINER_REFERENCE)
    snap_hosts = [p["variant"] for p in parts if p["variant"] in hosts and p["snap_beam_count"]]
    for selector, suffix, title in [
        (CLIP_STRIP, "", "V9 front clip wedge test strip"),
        (WIDE_CLIP_STRIP, "_wide", "V9 front clip wedge test strip, 2.90 to 3.30 mm"),
    ]:
        parts.append(dict(deepcopy(profile["components"]), **common, variant=selector,
                          part_role="calibration", taxonomy_5=ref["taxonomy_5"],
                          taxonomy_6="front_clip_test_strip" + suffix, taxonomy_7="v9",
                          product_name=title, strip=profile["front_clip_strip" + suffix],
                          compatible_frames=list(snap_hosts)))
    for selector, taxonomy, name in [
        (JOINER, "joiners", "Corner screw-beam joining brackets"),
        (PLYWOOD_JOINT, "plywood_joint", "Corner screw-beam to plywood joint"),
    ]:
        parts.append(dict(common, part_role="accessory", variant=selector, taxonomy_5=ref["taxonomy_5"],
                          taxonomy_6=taxonomy, taxonomy_7="v9", product_name=name,
                          reference_frame=JOINER_REFERENCE, compatible_frames=list(hosts)))
    host = next(p for p in parts if p["variant"] == CABINET_DESIGN["host"])
    parts.append(dict(common, part_role="array", variant=ARRAY, taxonomy_5=host["taxonomy_5"],
                      taxonomy_6="2x7_array", taxonomy_7="3_by_3", taxonomy_8="v9",
                      product_name="Three by three drawer array", array=deepcopy(ARRAY_DESIGN)))
    parts.append(dict(common, part_role="cabinet", variant=CABINET, taxonomy_5=host["taxonomy_5"],
                      taxonomy_6="2x7_array", taxonomy_7="3_by_3_plywood_cabinet", taxonomy_8="v9",
                      product_name="Three by three 2x7 drawer cabinet", cabinet=deepcopy(CABINET_DESIGN)))
    for record in parts:
        role = record["part_role"]
        if role in ("array", "cabinet"):
            cfg = record[role]
            frame = next(p for p in parts if p["variant"] == cfg["host"])
            if role == "cabinet":
                ends = 2 * cfg["units_across"] * cfg["units_high"]
                record["beam_adapter"] = dict(
                    profile["beam_adapter"], spacer="beam_adapter_6mm_to_3mm", cap="front_plug_6mm_beam",
                    trial="working_beam_adapter_trial.3mf", kit="working_beam_adapters_6mm.3mf",
                    screw_kit="working_screw_beam_spacers_6mm.3mf",
                    snap_ends=ends * frame["snap_beam_count"], screw_ends=ends * frame["screw_beam_count"])
            if "laser_cap" in frame:
                cap = frame["laser_cap"]
                record["laser_cap"] = dict(cap, count=cap["count"]*cfg["units_across"]*cfg["units_high"])
    from drawer_layout import BINS, records, joiner_choice
    for gap in range(profile["joiner_beams"]["min_gap"],profile["joiner_beams"]["max_gap"]+1):
        parts.append(dict(common, part_role="joiner_beam", variant=f"joiner-beam-{gap}",
                          taxonomy_5="joiner_beam",taxonomy_6=f"{gap}_mm_gap",taxonomy_7="v9",
                          product_name=f"V9 shared snap beam for a {gap} mm column gap",
                          reference_frame="2x7", beam=joiner_choice(gap)))
    for option in records():
        parts.append(option)
    tile = profile["printed_tile"]
    tile_face = dict(profile["face"], thickness_wall=tile["column_gap"])
    parts.append(dict(common, part_role="printed_module", variant="tile-209",
                      taxonomy_5=ref["taxonomy_5"], taxonomy_6="modular_face", taxonomy_7="v9",
                      product_name="Systempak 209 support-free half-lap tile pair, one wide by two tall",
                      container=CONTAINER, container_dimensions_mm=deepcopy(ref["container_dimensions_mm"]),
                      reference_frame="2x7",
                      module=dict(tile, face=tile_face, panel=ref["panel_thickness"], files=dict(A="3dpr_a", B="3dpr_b"),
                                  gauge_file="square_fit_gauge", laser_hole=ref["receiver_hole_width"],
                                  shift=ref["side_runner"]["offset_x"])))
    standard = parts[-1]
    tall = profile["tall_tiles"]
    def taller_tile(sku, tray, span, levels, name):
        files = {}
        for level in levels:
            prefix = "" if level == levels[0] else level + "_"
            stem = "3dpr_" + (level+"_" if len(levels)>1 else "")
            files[prefix+"A"] = stem + "a"
            files[prefix+"B"] = stem + "b"
        module = dict(standard["module"], sku=sku, span=span, levels=levels, files=files,
                      reference_height=ref["container_dimensions_mm"]["height"],
                      open_height=tray["height"]-tall["lid_height"], collar_height=tall["collar_height"],
                      open_body_width=tall["open_body_width"], open_rim_width=tray["across"],
                      rim_chamfer=tall["rim_chamfer"],
                      face=dict(tile_face, catch_tab_height=tall["catch_tab_height"]))
        return dict(standard, variant="tile-"+sku, taxonomy_5=f"systempak_{sku}_{tray['capacity_ml']}_ml",
                    product_name=f"Systempak {sku} support-free half-lap tiles, {name}",
                    container=tray["container"], module=module,
                    container_dimensions_mm={key:tray[key] for key in ("across","depth","height")})
    parts.append(taller_tile("213", BINS["213"], 2, ["full"], "one drawer per tile"))
    parts.append(taller_tile("214", BINS["214"], 3, ["top","middle","base"], "two drawers per three tiles"))
    # Keep the original 71 mm grid option for a column flanked by smaller bins.
    regular = taller_tile("214", BINS["214"], 3, ["full"], "one complete drawer per tile")
    regular.update(variant="tile-214-only",taxonomy_6="single_drawer_face")
    regular["module"].update(interface="regular", rows_per_tile=3)
    parts.append(regular)
    transition = taller_tile("214", BINS["214"], 3, ["top","middle","base"], "transition column")
    transition.update(variant="tile-214-transition",taxonomy_6="transition_face",
                      product_name="Systempak 214 transition from the 209/213 grid to single-drawer tiles")
    transition["module"].update(interface="transition", right_rows=3)
    parts.append(transition)
    # A 6 mm face seats the original 197 mm beams directly, without spacers.
    original = profile["beam_adapter"]
    for base in tuple(parts):
        if base["part_role"] != "printed_module":
            continue
        parts.append(dict(base, variant=base["variant"]+"-6mm", taxonomy_6=base["taxonomy_6"]+"_6_mm",
                          product_name=base["product_name"]+" (6 mm face)",
                          module=dict(base["module"],panel=original["original_panel_mm"]),
                          original_beam={k:original[k] for k in ("original_span_mm","original_panel_mm","stem_width_mm")}))
    for option in staggered_options(profile,ref,BINS):
        parts.append(option)
    return parts


def staggered_options(profile,ref,bins):
    """One constant-thickness part per ID. Keep old frames and laser layouts independent."""
    from math import sqrt, floor
    cfg = profile["staggered"]
    tile = profile["printed_tile"]
    tall = profile["tall_tiles"]
    face = dict(profile["face"],thickness_wall=cfg["column_gap"],catch_tab_height=tall["catch_tab_height"])
    row = ref["container_dimensions_mm"]["height"]+face["container_clearance"]+face["opening_height_extra"]+tile["row_gap"]
    usable = min(face["bed_width"],face["bed_height"])-2*cfg["bed_margin"]
    pad = cfg["pad_width"]
    upright = 1+floor((usable-pad)/row)
    diagonal = 1+floor((sqrt(2)*usable-2*pad)/row)
    options = []
    for panel in (ref["panel_thickness"],profile["beam_adapter"]["original_panel_mm"]):
        prefix = f"v10-{panel:g}mm"
        size = f"{panel:g}_mm_face"
        dims = dict(cfg, panel=panel, lap_depth=panel/2, row=row, face=face,
                    hole=round(ref["receiver_hole_width"]+2*tile["hole_allowance_per_side"],4),
                    top=tile["top"], seam=tile["seam"], shift=ref["side_runner"]["offset_x"],
                    cy=tile["top"]+face["depth_lip"]+tile["seat_below_lip"],
                    span=profile["beam_adapter"]["original_span_mm"]+2*(profile["beam_adapter"]["original_panel_mm"]-panel))
        base = dict(style="ai_version_10",version=10,part_role="staggered",
                    taxonomy_1="oobb",taxonomy_2="organization",taxonomy_3="storage",taxonomy_4="drawer_unit",
                    reference_frame="2x7",module=dims)
        if panel==6:
            base["original_beam"]={k:profile["beam_adapter"][k] for k in ("original_span_mm","original_panel_mm","stem_width_mm")}
        def item(kind,slug,family,detail,title,**values):
            return dict(base,kind=kind,variant=prefix+"-"+slug,taxonomy_5=family,taxonomy_6=detail,
                        taxonomy_7="v10",product_name=f"{title} ({panel:g} mm face)",**values)
        nominal = ref["front_plug"]["stem_width"]
        samples = []
        for step in range(-cfg["plug_steps"],cfg["plug_steps"]+1):
            delta = round(step*cfg["plug_step"],2)
            stem = round(nominal+delta,2)
            sign = "plus" if step>0 else "minus"
            suffix = f"_{sign}_{abs(delta):.1f}_mm_{stem:.1f}_mm_stem".replace(".","_") if step else ""
            sample = item("plug","plug"+suffix,"staggered_plug",size+suffix,
                          f"Flat cover plug, {stem:.1f} mm stem",delta_mm=delta,stem_mm=stem)
            options.append(sample)
            samples.append(dict(id=record_id(sample),stem_mm=stem,delta_mm=delta))
        options.append(item("fit_set","plug-set","staggered_plug_fit_set",size,"Plug fit set",samples=samples))
        options.append(item("spacer","spacer","staggered_edge_spacer",size,"Edge spacer",seats=1,angle=0))
        for count,angle,style in ((2,0,"pair"),(4,0,"two_short"),(6,0,"two_tall"),
                                  (upright,0,"vertical"),(diagonal,45,"diagonal")):
            options.append(item("border","border-"+style,"staggered_border",f"{size}_{count}_seat_{style}",
                                f"{count}-seat border, {style.replace('_',' ')}",seats=count,angle=angle))
        for sku,rows,bays in (("209",2,2),("213",2,1),("214",3,1)):
            bin = bins[sku]
            w = bin["across"]+face["container_clearance"]
            h = bin["height"]+face["container_clearance"]+face["opening_height_extra"]
            body = bin["height"]-tall["lid_height"]
            if sku=="209":
                h = face["depth_lip"]-tall["collar_height"]+body+cfg["floor_clearance"]
            spec = dict(dims,sku=sku,rows=rows,opening=[w,h],repeat=[w+cfg["column_gap"],rows*row],
                        opening_tops=[tile["top"]+i*row for i in range(bays)],
                        open_height=body,open_rim_width=bin["across"],collar_height=tall["collar_height"],
                        rim_chamfer=tall["rim_chamfer"],open_body_width=cfg["body_width_209"] if sku=="209" else tall["open_body_width"])
            opt = item("panel",sku,f"systempak_{sku}_{bin['capacity_ml']}_ml","staggered_"+size,
                       f"Systempak {sku} staggered panel",container=bin["container"])
            opt["module"]=spec
            options.append(opt)
    return options


def selected_options(part=None):
    options = get_current_options()
    if part is None:
        return options
    if part in STAGGERED:
        v10 = [o for o in options if o["part_role"]=="staggered"]
        if part in ("v10-panels","v10-plugs"):
            return [o for o in v10 if (o["kind"] in ("plug","fit_set"))==(part=="v10-plugs")]
        return [o for o in v10 if o["variant"].startswith(part+"-")]
    if part == LASER_ARRAYS:
        return [opt for opt in options if opt["part_role"] == "laser_array"]
    if part == JOINER_BEAMS:
        return [opt for opt in options if opt["part_role"] == "joiner_beam"]
    if part == LASER_CAPS:
        return [opt for opt in options if "laser_cap" in opt]
    if part == BEAM_ADAPTERS:
        return [opt for opt in options if "beam_adapter" in opt]
    if part not in {opt["variant"] for opt in options}:
        raise ValueError(f"Unknown V9 part {part!r}")
    wanted = {part}
    # Each tall kit includes a mixed example using the smaller printed modules.
    suffix = "-6mm" if part.endswith("-6mm") else ""
    if part in ("tile-213"+suffix, "tile-214"+suffix):
        wanted.add("tile-209"+suffix)
    if part == "tile-214"+suffix:
        wanted.add("tile-213"+suffix)
    if part == "tile-214-transition"+suffix:
        wanted.update(name+suffix for name in ("tile-209","tile-213","tile-214-only"))
    if part in (JOINER, PLYWOOD_JOINT):
        wanted.update(next(o["compatible_frames"] for o in options if o["variant"] == JOINER))
    if part == ARRAY:
        wanted.add(ARRAY_DESIGN["host"])
    if part == CABINET:
        wanted.add(CABINET_DESIGN["host"])
    return [o for o in options if o["variant"] in wanted]


def record_id(option):
    return build_oomp_id(option.copy())


def main(part=None, **kwargs):
    records = []
    for option in selected_options(part):
        records.append(dict(option, oobb_details=deepcopy(option)))
    write_extras(records)
