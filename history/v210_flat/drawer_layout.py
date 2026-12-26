"""The planner, population and laser cutter use the same front elevation, +Y down."""
from pathlib import Path
import math
import re
import yaml
from oomp_populate_helper import build_oomp_id

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config"
SERIES = yaml.safe_load((ROOT / "drawer_series.yaml").read_text())
BINS = SERIES["bins"]
BRACKET = SERIES["bracket"]
PROFILE = yaml.safe_load((ROOT / "v210_profile.yaml").read_text(encoding="utf8"))
FACE = PROFILE["face"]
COMP = PROFILE["components"]
STOCK = BRACKET["stock"]
INSET = FACE["drawer_border_edge"] - FACE["outer_mount_offset"]
# Reserve space for the full 45.2 mm corner clamp and the 14.4 mm plywood joint.
EDGE_Y = BRACKET["offset"] + BRACKET["radius"] - STOCK/2 + 7.2 + 0.6
COLUMN_GAP = PROFILE["printed_tile"]["column_gap"]
RUNNER = COMP["side_runner"]
# Two independent beams must clear one another at their 12 mm centre stops.
SPLIT_GAP = RUNNER["stop_max_x"] - RUNNER["stop_min_x"] + 2*FACE["outer_mount_offset"] + .2
UPRIGHT_PITCHES = (32.5, 34.5, 41.5)
# plywood seam brackets, measured from the inside of the horizontal boards.
CAP_INSETS = dict(top=13.6, bottom=10.5)
DEFAULTS = dict(name="", bin="209", columns=3, rows=7, shape="square", width=400, height=400)
FIT = dict(across=FACE["container_clearance"],
           vertical=FACE["container_clearance"] + FACE["opening_height_extra"],
           clearance=0.5, corner=0.5)


def joiner_choice(gap):
    """Round the runner only. The actual face pitch and receiver centres stay exact."""
    limits = PROFILE["joiner_beams"]
    if gap is None or gap > limits["max_gap"]:
        return None
    if gap < limits["min_gap"]:
        raise ValueError("Shared runners require at least 3 mm between columns")
    nominal = math.floor(gap+.5)
    extension = round(nominal-FACE["thickness_wall"],5)
    return dict(gap_mm=nominal, extension_mm=extension, runner_mm=round(RUNNER["width"]+extension,5))


def beam_schedule(p):
    choice = joiner_choice(p["column_gap"])
    shared = sum(not m["screw"] and bool(m.get("extension")) for m in p["mounts"])
    wide_screws = sum(m["screw"] and bool(m.get("extension")) for m in p["mounts"])
    screws = sum(m["screw"] for m in p["mounts"])
    return dict(joiner=choice, shared=shared, standard_snap=len(p["mounts"])-screws-shared,
                standard_screw=screws-wide_screws, wide_screw=wide_screws)


def clean(data, save=False):
    if not isinstance(data, dict) or set(data) - DEFAULTS.keys() - FIT.keys() - {"mode", "row_gap"}:
        raise ValueError("Expected array settings.")
    d = dict(DEFAULTS, **FIT, mode="manual")
    d.update(data)
    d.pop("row_gap", None)  # Legacy requests may still include a manual gap.
    if d["bin"] not in tuple(BINS) or d["mode"] not in ("manual", "fill") or d["shape"] not in ("square", "rectangle"):
        raise ValueError("Choose a listed bin, layout and surround.")
    if not isinstance(d["name"], str) or len(d["name"]) > 56:
        raise ValueError("Use up to 56 characters for the name.")
    d["name"] = d["name"].strip()
    if save and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,55}", d["name"]):
        raise ValueError("Start the name with a letter or number. Use spaces, underscores or hyphens.")
    if d["shape"] == "square":
        d["height"] = d["width"]
    for key, lo, hi in (("columns",1,32),("rows",1,90),("across",0.4,3),
                        ("vertical",0.5,8),("width",1,3000),
                        ("height",1,3000),("clearance",0.1,1.5),("corner",0.2,2)):
        if key in ("columns","rows") and d["mode"]=="fill":
            d[key] = DEFAULTS[key]
        v = d[key]
        if type(v) not in (float,int) or not lo <= v <= hi or not math.isfinite(v):
            raise ValueError(f"Set {key.replace('_',' ')} between {lo} and {hi}.")
        if key in ("rows","columns") and int(v) != v:
            raise ValueError("Rows and columns must be whole numbers.")
        d[key] = round(float(v), 3) if key not in ("rows","columns") else int(v)
    return d


def layout(data, save=False):
    d = clean(data, save)
    bin_spec = BINS[d["bin"]]
    w, h = bin_spec["across"] + d["across"], bin_spec["height"] + d["vertical"]
    gap = d["clearance"]
    W, H = (d[k]+2*(STOCK+gap) for k in ("width","height"))
    extra = BRACKET["radius"] - STOCK/2
    width, height = W+2*extra, H+2*extra
    edge = STOCK + INSET
    offset = FACE["outer_mount_offset"]
    available = W-2*(edge+offset)
    shift = FACE["depth_lip"] + COMP["beam_running_height"] - COMP["tongue_height"]/2
    span = H-2*(EDGE_Y+STOCK+abs(shift-h/2))
    min_pitch = h + FACE["thickness_wall"]
    max_cols = min(32, math.floor((available+COLUMN_GAP+1e-7)/(w+COLUMN_GAP)))
    max_rows = min(90, 1+math.floor((span+1e-7)/min_pitch))
    if d.pop("mode") == "fill":
        if min(max_cols,max_rows) < 1:
            raise ValueError("No complete bay fits including the corner brackets.")
        d["columns"], d["rows"] = max_cols, max_rows
    c, r = d["columns"], d["rows"]
    if c > max_cols or r > max_rows:
        need_w = c*w+(c-1)*COLUMN_GAP+2*(edge+offset-STOCK-gap)
        need_h = (r-1)*min_pitch+2*(EDGE_Y+abs(shift-h/2)-gap)
        raise ValueError(f"This grid needs at least {need_w:g} x {need_h:g} mm. Use Fill max or enlarge the face.")

    # Locate the two outer seats first. Every intermediate lip takes an
    # equal share of the distance between them, without rounding the pitch.
    px = (available-w)/(c-1) if c>1 else w+COLUMN_GAP
    first_x = (W-(c-1)*px)/2
    column_gap = round(px-w,9) if c>1 else None
    choice = joiner_choice(column_gap)
    split = c>1 and choice is None
    extension = choice["extension_mm"] if choice else 0

    # Use stock double brackets on the end intervals when they fit. Spread
    # the remaining rows through the centre. A single seat needs no pitch.
    py = span/(r-1) if r>1 else min_pitch
    fixed = next((v for v in reversed(UPRIGHT_PITCHES)
                  if min_pitch <= v and v <= py+1e-7 and
                  (r>=4 or (r==2 and abs(v-py)<1e-7))), None)
    steps = [py]*(r-1)
    if fixed and r>=4:
        steps = [fixed]+[(span-2*fixed)/(r-3)]*(r-3)+[fixed]
    top = (H-h-sum(steps))/2
    row_tops = [round(top+sum(steps[:i]),9) for i in range(r)]
    groups = [(0,)]
    if fixed:
        groups = [(0,1)]
        if r>=4:
            groups.append((r-2,r-1))
    elif r>1:
        groups.append((r-1,))
    # A single centred column may be far from the plywood. Keep its runner
    # seats on the lips and put the structural screws on the edge datum.
    spare = round((available-w)/2,9) if c==1 else 0
    separate = spare >= SPLIT_GAP-2*offset
    screw_extension = 0 if separate else spare
    screw_rows = {i for group in groups for i in group}
    relief = extra + d["corner"]
    arm = BRACKET["offset"] + relief
    mounts = []
    plates = []
    for row, start in enumerate(row_tops):
        y = round(start+shift,5)
        screw = row in screw_rows and not separate
        for col in range(c):
            centre = first_x+col*px
            if col==0 or split:
                x = edge if c==1 and not separate and screw else centre-w/2-offset
                mount = dict(x=round(x,5), y=y, screw=screw and col==0, support=False)
                if screw_extension and screw:
                    mount.update(extension=screw_extension,reverse=True)
                mounts.append(mount)
            if col==c-1 or split:
                x = W-edge if c==1 and not separate and screw else centre+w/2+offset
                mount = dict(x=round(x,5), y=y, screw=screw and col==c-1, support=False)
                if screw_extension and screw:
                    mount.update(extension=screw_extension)
                mounts.append(mount)
            else:
                # Preserve the 209 latch location independently of runner rounding.
                x = centre+px/2+COMP["runner_alignment"]["shared_receiver_offset_x"]+(column_gap-COLUMN_GAP)/2
                mounts.append(dict(x=round(x,5), y=y, screw=False, support=False, extension=extension))
    for side in ("left","right"):
        left = side == "left"
        x = round(edge if left else W-edge,5)
        for group in groups:
            holes = []
            for row in group:
                y = round(row_tops[row]+shift,5)
                holes.append([x,y])
                if separate:
                    mounts.append(dict(x=x,y=y,screw=True,support=True))
            plates.append(dict(side=side,part="plywood_double_m6" if fixed else "edge_joint_m6",
                               holes=holes,m6=[round(STOCK/2 if left else W-STOCK/2,5),
                                                round((holes[0][1]+holes[-1][1])/2,6)]))
    # The seam brackets tie two square receivers to each horizontal board.
    # Turn the supports about their length to keep the stops outside the bays.
    for side, distance in CAP_INSETS.items():
        top_edge = side == "top"
        y = round(STOCK+distance if top_edge else H-STOCK-distance,5)
        holes = []
        for x in (round(W/2-INSET,5),round(W/2+INSET,5)):
            holes.append([x,y])
            mounts.append(dict(x=x,y=y,screw=True,support=True,turn=90 if top_edge else -90))
        plates.append(dict(side=side,part="plywood_seam_"+side+"_m6",holes=holes,
                           m6=[round(W/2,5),round(STOCK/2 if top_edge else H-STOCK/2,5)]))
    corners = []
    a = STOCK/2
    for x,y,turn in ((a,a,0),(W-a,a,90),(W-a,H-a,180),(a,H-a,270)):
        corners.append(dict(x=round(x,5),y=round(y,5),turn=turn))
    boards = []
    for side,x,y,a,b in (("Top",0,0,W-STOCK,STOCK),("Right",W-STOCK,0,STOCK,H-STOCK),
                         ("Bottom",STOCK,H-STOCK,W-STOCK,STOCK),("Left",0,STOCK,STOCK,H-STOCK)):
        boards.append(dict(side=side,x=round(x,5),y=round(y,5),w=round(a,5),h=round(b,5),
                           length=round(max(a,b),5)))
    return dict(settings=d, bin_spec=bin_spec, bracket=BRACKET, boards=boards, mounts=mounts,
                plates=plates, corners=corners, cap_insets=CAP_INSETS, stock=STOCK, depth=209, panel=COMP["panel_thickness"],
                hole=COMP["receiver_hole_width"], W=round(W,5), H=round(H,5),
                outer=[round(width,5),round(height,5)], count=2*c*r, opening=[w,h],
                pitch=[px,py], first=[first_x,top], row_tops=row_tops, upright_pitch=fixed,
                margins=dict(side=round(first_x-w/2-STOCK,5), end=round(top-STOCK,5)),
                column_gap=column_gap, runner_extension=extension, screw_extension=screw_extension,
                row_gaps=[round(step-h,5) for step in steps],
                row_gap=round(steps[0]-h,5) if steps else None,
                face=[round(v-2*(STOCK+gap),5) for v in (W,H)], arm=arm, relief=relief,
                inset=INSET, joint_pitch=round(INSET+STOCK/2,5))


def configuration(data):
    plan = layout(data, save=True)
    d = plan["settings"]
    slug = re.sub("[ _-]+","_",d["name"].lower()).strip("_")
    if slug in {"con","prn","aux","nul"} or re.fullmatch("(com|lpt)[1-9]",slug):
        raise ValueError("Choose a name that can be used as a Windows folder.")
    taxonomy = dict(taxonomy_1="oobb",taxonomy_2="organization",taxonomy_3="storage",
                    taxonomy_4="drawer_unit",taxonomy_5="laser_array",taxonomy_6=slug,taxonomy_7="v210")
    return dict(schema=4, id=build_oomp_id(taxonomy.copy()), taxonomy=taxonomy, plan=plan)


def read_config(path):
    doc = yaml.safe_load(path.read_text(encoding="utf8"))
    try:
        expected = configuration(doc["plan"]["settings"])
    except (TypeError, KeyError, ValueError) as exc:
        raise ValueError(f"Invalid configuration in {path}: {exc}") from exc
    if doc != expected or path.parent.name != expected["id"]:
        raise ValueError(f"Stale dimensions or mismatched ID in {path}. Save the design again.")
    return doc


def records(root=None):
    root = CONFIG if root is None else root
    if root.exists():
        for directory in sorted(root.iterdir()):
            if directory.is_dir() and directory.name.endswith("_v210") and not directory.name.startswith("."):
                doc = read_config(directory / "working.yaml")
                plan = doc["plan"]
                d = plan["settings"]
                yield dict(doc["taxonomy"],version=210,style="ai_version_210",part_role="laser_array",
                           variant="laser-"+doc["taxonomy"]["taxonomy_6"],product_name=d["name"],
                           container=plan["bin_spec"]["container"],column=d["columns"],row=d["rows"],
                           drawer_count=plan["count"],plan=plan)
