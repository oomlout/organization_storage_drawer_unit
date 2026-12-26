"""Refresh the portable subset of the two sibling OOMP catalogues."""
from pathlib import Path
import argparse
import yaml

ROOT = Path(__file__).resolve().parent
BRACKET = "oobb_part_organize_shelf_bracket_corner_l_12_mm_stock_m6_long_30_mm_offset_19_mm_depth"


def ingest(**kwargs):
    packaging = Path(kwargs.get("packaging", ROOT.parent / "oomp_packaging_version_5"))
    shelf = Path(kwargs.get("shelf", ROOT.parent / "oomlout_oobb_part_organize_shelf_unit_version_5"))
    bins = {}
    parts = packaging / "parts"
    paths = sorted(parts.glob("*109_mm_width_86_mm_height*/working.yaml"))
    # The 550 ml pot shares the 86 mm opening but is 1 mm shorter front to back.
    paths.extend(parts.glob("*108_mm_width_86_mm_height*_systempak_214/working.yaml"))
    for path in paths:
        p = yaml.safe_load(path.read_text(encoding="utf8"))
        if p["taxonomy_14"] != "systempak" or p["taxonomy_3"] != "rectangle":
            continue
        if p["id"] != path.parent.name:
            raise ValueError(path)
        def mm(n):
            return int(p[f"taxonomy_{n}"].split("_")[0])
        bins[str(p["taxonomy_15"])] = dict(container=p["id"], capacity_ml=mm(4),
                                           depth=mm(5), across=mm(6), height=mm(7))
    if not set(map(str, range(209, 215))) <= bins.keys():
        raise ValueError("Incomplete Systempak catalogue")
    p = yaml.safe_load((shelf / "parts" / BRACKET / "working.yaml").read_text(encoding="utf8"))
    b = p["bracket"]
    assert p["id"] == BRACKET and b["stock_mm"] == 12 and b["outer_offset_mm"] == 30
    assert b["thickness"] + b["guide_depth_mm"] == 19
    bracket = dict(id=BRACKET, stock=b["stock_mm"], offset=b["outer_offset_mm"],
                   radius=b["bars"][0][3], plate=b["thickness"], grip=b["guide_depth_mm"],
                   hole_diameter=2*b["circles"][0]["r"], channel_clearance=b["clearance_mm"])
    return dict(bins=bins, bracket=bracket)


def ingest_corners(**kwargs):
    """Keep the two exact shelf solids and their plan view available offline."""
    shelf = Path(kwargs.get("shelf", ROOT.parent / "oomlout_oobb_part_organize_shelf_unit_version_5"))
    dest = ROOT / "source_file" / "laser_brackets"
    dest.mkdir(parents=True,exist_ok=True)
    for kind, axis in (("corner_l","y"),("corner_l_mirror","x")):
        key = BRACKET.replace("corner_l",kind)
        src = shelf / "parts" / key
        item = yaml.safe_load((src/"working.yaml").read_text(encoding="utf8"))
        b = item["bracket"]
        if item["id"] != key or b["edge_hole"]["axis"] != axis:
            raise ValueError(f"Incorrect corner hand in {key}")
        (dest/(kind+".scad")).write_bytes((src/"3dpr.scad").read_bytes())
        if kind=="corner_l":
            import json
            profile = dict(id=key,outline=b["outline"],holes=b["circles"])
            (dest/"corner.json").write_text(json.dumps(profile)+"\n",encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packaging", "shelf"):
        parser.add_argument("--"+name, default=argparse.SUPPRESS)
    options = vars(parser.parse_args())
    source = ingest(**options)
    ingest_corners(**options)
    (ROOT / "drawer_series.yaml").write_text(yaml.safe_dump(source, sort_keys=False), encoding="utf8")
