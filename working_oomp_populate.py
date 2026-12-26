"""V210 parts only. The shared beam interface is a parameter set, never a frame SKU."""
from copy import deepcopy
from pathlib import Path

import yaml
from oomp_populate_helper import build_oomp_id, write_extras

PROFILE = Path(__file__).with_name("v210_profile.yaml")
LASER_CAP = "front_plug_square_laser_3mm"
JOINT_PLATE_MM = 3.0
LASER_ARRAYS = "laser-arrays"
JOINER_BEAMS = "joiner-beams"
BEAM_GROUPS = (JOINER_BEAMS,"joiner-beams-3mm","joiner-beams-6mm")
STAGGERED = ("v210","v210-6mm","v210-plugs","v210-panels")


def beam_interface(profile=None):
    if profile is None:
        profile = yaml.safe_load(PROFILE.read_text(encoding="utf8"))
    return dict(deepcopy(profile["components"]),
                frame_definition=dict(profile["face"],face_edge_y=2),
                container_dimensions_mm=profile["beam_datum"],
                laser_cap=dict(profile["laser_cap"],component=LASER_CAP))


def beam_span(profile, face):
    original = profile["beam_adapter"]
    return original["original_span_mm"] + 2*(original["original_panel_mm"]-face)


def get_current_options():
    from drawer_layout import BINS, records, joiner_choice
    profile = yaml.safe_load(PROFILE.read_text(encoding="utf8"))
    common = dict(style="ai_version_210",version=210,taxonomy_1="oobb",
                  taxonomy_2="organization",taxonomy_3="storage",taxonomy_4="drawer_unit")
    parts = []
    limits = profile["joiner_beams"]
    defaults = {}
    ref = beam_interface(profile)
    for face in (ref["panel_thickness"],profile["beam_adapter"]["original_panel_mm"]):
        span = beam_span(profile,face)
        for gap in range(limits["min_gap"],limits["max_gap"]+1):
            default = gap == profile["staggered"]["column_gap"]
            if face == 6 and not default:
                continue
            # Preserve the original 3 mm face selectors for the laser planner.
            variant = f"joiner-beam-{gap}" + ("" if face == 3 else f"-{face:g}mm")
            name = f"V210 beam for {face:g} mm faces, {gap} mm gap, {span:g} mm span"
            beam = dict(common,part_role="joiner_beam",kind="joiner_beam",variant=variant,
                        taxonomy_5="joiner_beam",taxonomy_6=f"{face:g}_mm_face_{gap}_mm_gap",
                        taxonomy_7="v210",face_mm=face,beam_span_mm=span,is_default=default,
                        product_name=name + (" (default)" if default else ""),beam=joiner_choice(gap))
            if face == profile["beam_adapter"]["original_panel_mm"]:
                beam["original_beam"] = deepcopy(profile["beam_adapter"])
            if default:
                beam["taxonomy_8"] = "default"
                defaults[face] = record_id(beam)
            parts.append(beam)
    for option in staggered_options(profile,ref,BINS):
        if option["kind"] == "panel":
            option["joiner_beam_id"] = defaults[option["module"]["panel"]]
        parts.append(option)
    from modular_layout import hardware
    from part_details import load_definitions
    for item in hardware(profile):
        parts.append(item)
    parts = load_definitions(PROFILE.parent,parts,profile)
    for option in records():
        parts.append(option)
    if any(p["version"] != 210 or p["taxonomy_7"] != "v210" for p in parts):
        raise ValueError("Only V210 records can enter production")
    if len({p["variant"] for p in parts}) != len(parts) or len({record_id(p) for p in parts}) != len(parts):
        raise ValueError("Duplicate V210 part")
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
    for panel in (profile["beam_adapter"]["original_panel_mm"],):
        prefix = f"v210-{panel:g}mm"
        size = f"{panel:g}_mm_face"
        dims = dict(cfg, panel=panel, lap_depth=panel/2, row=row, face=face,
                    hole=round(ref["receiver_hole_width"]+2*tile["hole_allowance_per_side"],4),
                    top=tile["top"], seam=tile["seam"], shift=ref["side_runner"]["offset_x"],
                    cy=tile["top"]+face["depth_lip"]+tile["seat_below_lip"],
                    span=beam_span(profile,panel))
        base = dict(style="ai_version_210",version=210,part_role="staggered",
                    taxonomy_1="oobb",taxonomy_2="organization",taxonomy_3="storage",taxonomy_4="drawer_unit",
                    module=dims)
        if panel==6:
            base["original_beam"]={k:profile["beam_adapter"][k] for k in ("original_span_mm","original_panel_mm","stem_width_mm")}
        def item(kind,slug,family,detail,title,**values):
            return dict(base,kind=kind,variant=prefix+"-"+slug,taxonomy_5=family,taxonomy_6=detail,
                        taxonomy_7="v210",product_name=f"{title} ({panel:g} mm face)",**values)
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
    if part in (None,"v210"):
        return options
    if part in ("wrap-hardware","wraps"):
        return [o for o in options if o["part_role"]==("wrap_hardware" if part=="wrap-hardware" else "modular_wrap")]
    if part in STAGGERED:
        v210 = [o for o in options if o["part_role"]=="staggered"]
        if part in ("v210-panels","v210-plugs"):
            return [o for o in v210 if (o["kind"] in ("plug","fit_set"))==(part=="v210-plugs")]
        return [o for o in options if o["variant"].startswith(part+"-") or
                (o.get("is_default") and part==f"v210-{o['face_mm']:g}mm")]
    if part == LASER_ARRAYS:
        return [opt for opt in options if opt["part_role"] == "laser_array"]
    if part in BEAM_GROUPS:
        return [o for o in options if o["part_role"] == "joiner_beam" and
                part in (JOINER_BEAMS, f"joiner-beams-{o['face_mm']:g}mm")]
    matches = [o for o in options if o["variant"] == part]
    if not matches:
        raise ValueError(f"Unknown V210 part {part!r}")
    return matches


def record_id(option):
    return build_oomp_id(option.copy())


def main(part=None, **kwargs):
    records = []
    for option in selected_options(part):
        records.append(dict(option, oobb_details=deepcopy(option)))
    write_extras(records)
