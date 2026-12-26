"""Project_base definitions. Expand V210 dimension recipes at population time."""
from pathlib import Path
from functools import lru_cache
import yaml
import working_cad
from oomp_populate_helper import build_oomp_id

SOURCE=Path("config/part_details")


@lru_cache(maxsize=150)
def read_definition(path, stamp):
    return yaml.safe_load(path.read_text(encoding="utf-8-sig"))


def load_definitions(root, recipes, profile):
    from modular_layout import plan, definition, FAMILY
    by_id={build_oomp_id(r.copy()):r for r in recipes}
    sequence={key:i for i,key in enumerate(by_id)}
    parts=[]
    setups=[]
    for path in sorted((root/SOURCE).glob("*/working.yaml")):
        if path.parent.name.startswith("."):
            continue
        doc=read_definition(path,path.stat().st_mtime_ns)
        key=path.parent.name
        if build_oomp_id(doc.copy())!=key or doc["taxonomy_7"]!="v210":
            raise ValueError(f"Check V210 taxonomy in {path}")
        working_cad.validate(doc)
        if not working_cad.enabled(doc,"scad"):
            continue
        if doc["oobb_type"]==FAMILY:
            setups.append(doc)
            continue
        if key not in by_id or doc["oobb_type"]!=by_id[key]["part_role"]:
            raise ValueError(f"Missing CAD recipe for {key}")
        item=by_id[key]
        if item["variant"]!=doc["recipe"]:
            raise ValueError(f"Check recipe in {path}")
        parts.append(item)
    # Preserve numerical gap and fit-trial order, independent of folder spelling.
    parts.sort(key=lambda r:sequence[build_oomp_id(r.copy())])
    for doc in setups:
        d=doc["setup"]
        key,source=definition(d)
        if key!=build_oomp_id(doc.copy()):
            raise ValueError("The setup name and taxonomy must agree")
        panel,=[r for r in parts if r["kind"]=="panel" and r["module"]["sku"]==str(d["bin"])]
        resolved=plan(d,panel,profile)
        catalog={}
        for r in parts:
            kind=r["kind"]
            if r["part_role"]=="wrap_hardware":
                name=kind
            elif r==panel:
                name="panel"
            elif kind=="joiner_beam" and r["face_mm"]==6 and r["is_default"]:
                name="snap_beam"
            elif kind=="plug" and r["delta_mm"]==0:
                name="plug"
            elif kind in ("spacer","border"):
                name=f'edge_{r["seats"]}'
            else:
                continue
            if name in resolved["bom"]:
                catalog[name]=build_oomp_id(r.copy())
        if set(catalog)!=set(resolved["bom"]):
            raise ValueError(f"Missing hardware {set(resolved['bom'])-set(catalog)}")
        parts.append(dict(source,version=210,style="ai_version_210",part_role=FAMILY,kind=FAMILY,
                          product_name=d["name"],variant="wrap-"+doc["taxonomy_6"],plan=resolved,
                          container=panel["container"],catalog=catalog))
    return parts
