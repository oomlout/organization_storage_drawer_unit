import copy
import oobb


def validate_trimmed_panel(path):
    """A flush OpenSCAD cut can leave zero-area faces at the rail boundary."""
    import trimesh
    mesh=trimesh.load_mesh(path)
    keep=mesh.nondegenerate_faces()
    if not keep.all():
        volume=mesh.volume
        bounds=mesh.bounds.copy()
        mesh.update_faces(keep)
        mesh.remove_unreferenced_vertices()
        if not mesh.is_volume or abs(mesh.volume-volume)>.00001 or (bounds!=mesh.bounds).any():
            raise ValueError("Unexpected change to the trimmed top panel")
        mesh.export(path)
        mesh=trimesh.load_mesh(path)
    if not mesh.is_volume or not mesh.nondegenerate_faces().all() or mesh.body_count!=1:
        raise ValueError("Invalid top panel after trimming")


def wrapped_assembly(folder,plan,items,export):
    import json
    from working_scad_container_cutout import plywood_drills,trim_top_keys
    from openscad_cli import openscad
    colours=dict(teal="#00b1b7",black="#31373c",graphite="#38424a",yellow="#fec601",ply="#dcb681")
    lines=["// X right, Y into unit, Z up. Dimensions in mm.", "rotate([-90,0,0]) {"]
    top=folder/"cad"/"installed_top.scad"
    top.write_text("// Assembly reference after trimming. Print the regular panel.\n"
                   "use <panel.scad>\ndifference() {\n  v210_item();\n  "+trim_top_keys(plan)+"\n}\n")
    if export:
        openscad(top,top.with_suffix(".stl"),"--export-format=binstl")
        validate_trimmed_panel(top.with_suffix(".stl"))
    for b in plan["boards"]:
        side=b["side"]
        transform=('multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0]])' if side in ("left","right")
                   else 'multmatrix([[1,0,0,0],[0,0,1,0],[0,1,0,0]])')
        path=folder/"cad"/("ply_"+side+".scad")
        path.write_text(f'$fn=48;\n{transform} difference() {{\ncube([{b["length"]},{b["depth"]},{b["thickness"]}]);\n'
                        +plywood_drills(b)+"\n}\n")
        if export:
            openscad(path,path.with_suffix(".stl"),"--export-format=binstl")
    for i in items:
        name=i.get("model",i["name"])
        model=f'import("cad/{name}.stl");' if export else f'{{ include <cad/{name}.scad> }}'
        lines.append(f'color("{colours[i["colour"]]}") multmatrix({json.dumps(i["transform"])}) {model}')
    (folder/"assembly.scad").write_text("\n".join(lines+["}"])+"\n")


def wrap_beam_params(**kwargs):
    from working_oomp_populate import beam_interface
    from modular_layout import dimensions
    profile=dimensions()
    p=full_depth_beam(profile["beam_adapter"],**beam_interface(profile))
    cfg=profile["wrap"]
    p["screw"]["length"]=cfg["screw_length"]
    p["screw"]["flange_size"][2]=cfg["flange"]
    p["laser_runner_extension"]=profile["staggered"]["column_gap"]-profile["face"]["thickness_wall"]
    return p


def wrap_mount(**kwargs):
    from working_scad_container_cutout import mount_holes
    cfg,reach,shift=kwargs["wrap"],kwargs["reach"],kwargs["shift"]
    flange=cfg["flange"]
    outside=reach+cfg["wing_clearance"]
    part=oobb.get_default_thing(type="wrap_mount")
    def block(x,y,z,w,h,d):
        oobb.append_full(part,type="positive",shape="cube",m="",size=[w,h,d],pos=[x,y,z])
    # Local X points out over the board. The thin neck passes between adjacent rims.
    block(-5,-5,0,11 if shift else reach+5,10,flange)
    if shift:
        block(5,shift-1.4,0,reach-cfg["stock"]-4,2.8,flange)
    hw=cfg["return_half_width"]
    block(reach-cfg["stock"],-hw,0,cfg["stock"]+cfg["wing_clearance"]+cfg["wing"],2*hw,flange)
    block(outside,-hw,0,cfg["wing"],2*hw,flange+cfg["pilot_depth_position"]+9)
    p=frame_parameters(**wrap_beam_params())
    block(-2.5,-2.5,flange-.1,5,5,p["screw"]["adapter_engagement"]+.1)
    mount_holes(part,cfg,reach)
    return part
from working_oomp_populate import LASER_CAP

# Current side-printed V210 beams: allow the bin to project through each face.
# Override with beam_depth_reduction_per_end in the SCAD-stage inputs (0 restores
# full depth). This reduces the span, never the retaining pins or screw guides.
V210_BEAM_DEPTH_REDUCTION_PER_END = 7.5


def component_parameters(**kwargs):
    """Resolve and check the common V210 beam, receiver and latch dimensions."""
    import math
    p = copy.deepcopy(kwargs)
    for key in ['panel_thickness','receiver_hole_width','receiver_hole_height',
                'neck_width','tongue_height','grip_width','grip_length',
                'hook_projection','hook_land','lead_angle']:
        if not isinstance(p[key], (int,float)) or not math.isfinite(p[key]) or p[key] <= 0:
            raise ValueError('Invalid V210 dimension: '+key)
    if not 20 <= p['lead_angle'] <= 45:
        raise ValueError('V210 lead angle must be 20â€“45 degrees')
    if p['receiver_hole_height'] <= p['tongue_height'] or p['receiver_hole_width'] <= p['neck_width']:
        raise ValueError('V210 rigid tongue needs positive clearance')
    p['outer'] = p['neck_width']/2
    p['hook_ramp'] = p['hook_projection']/math.tan(math.radians(p['lead_angle']))
    p['side_clearance'] = (p['receiver_hole_width']-p['neck_width'])/2
    p['deflection'] = p['hook_projection']-p['side_clearance']+.1
    p['retention_overlap'] = p['hook_projection']-p['side_clearance']
    if p.get('permanent_snap_test'):
        # Here the middle arms TOUCH at the hook as it passes the receiver.
        # Never use the older extra 0.1 mm flex: it would interpenetrate them.
        p['deflection']=p['hook_projection']-p['side_clearance']
        p['required_arm_contact']=True
    if p.get('drop_loop'):
        d=p['drop_loop']
        d['eye_far']=d['eye_near']+d['eye_depth']
        d['tip_y']=d['eye_far']+d['nose_thickness']
        d['axial_play']=d['eye_far']-d['key_depth']-p['panel_thickness']
        d['wall_thickness']=(p['neck_width']-d['eye_width'])/2
        if (min(d['wall_thickness'],d['nose_thickness'])<1.4 or
            d['eye_width']<=d['key_width'] or d['eye_depth']<=d['key_depth'] or
            d['eye_near']<p['panel_thickness'] or d['key_near']<=d['eye_near'] or
            d['key_near']+d['key_depth']>=d['eye_far'] or
            d['key_length']<=p['receiver_hole_height'] or d['key_head_width']<=d['eye_width']):
            raise ValueError('Loop/key requires retained walls, insertion clearance and positive stops')
    for t in p['trials']:
        if t.get('technique')=='drop_loop':
            t['tip_y']=p['drop_loop']['tip_y']
            t['axial_clearance']=p['drop_loop']['axial_play']
            continue
        t['shoulder_y'] = p['panel_thickness']+t['axial_clearance']
        t['tip_y'] = t['shoulder_y']+p['hook_land']+p['hook_ramp']+p['tip_land']
        if p.get('finger_count',5)==4:
            t['root_radius']=p['outer']-t.get('root_thickness',t['arm_thickness'])
        else:
            t['root_radius'] = (p['outer']-t['arm_thickness']-p['pilot_half_width'])/2
        t['effective_root_y'] = p['spring_root_y']+2*max(.5,t['root_radius'])
        t['spring_length'] = t['shoulder_y']-t['effective_root_y']
        strength_thickness=t.get('root_thickness',t['arm_thickness']) if p.get('permanent_snap_test') else t['arm_thickness']
        t['strain_proxy'] = 1.5*strength_thickness*p['deflection']/t['spring_length']**2
        t['stiffness_proxy'] = t['arm_thickness']**3/t['spring_length']**3
        if t['root_radius'] < .59 or t['axial_clearance'] < .05:
            raise ValueError('V210 needs open spring slots and positive end clearance')
        if p.get('permanent_snap_test'):
            t['closed_arm_gap']=2*(p['outer']-t['tip_thickness']-p['deflection'])
            t['closed_hook_width']=2*(t['tip_thickness']+p['hook_projection'])
            if abs(t['closed_arm_gap'])>1e-6 or abs(t['closed_hook_width']-p['receiver_hole_width'])>1e-6:
                raise ValueError('Permanent hooks must require full arm contact and still pass the hole')
        elif p['outer']-t['arm_thickness']-p['deflection'] <= p['pilot_half_width']+.1:
            raise ValueError('V210 compressed arm would hit the rigid pilot')
    if p.get('finger_count',5)==4:
        p['outer_strip_width']=p['grip_width']/2-p['outer']-p['outer_release_width']
        if p['outer_strip_width']<1.5:
            raise ValueError('Four-finger outer seating strips must stay substantial')
        p['keeper']['stem_height']=p['tongue_height']
        p['keeper']['tip_y']=p['keeper']['head_start_y']+p['keeper']['head_length']
    if p.get('front_plug_test'):
        s=p['front_plug'];trial=p['trials'][0]
        limits = {}
        if p.get('connector_view') == LASER_CAP:
            limits = p['laser_cap']
            if p['panel_thickness'] != limits['panel_thickness'] or p['panel_thickness'] != 3:
                raise ValueError('Laser clip requires a 3 mm face')
            s['stem_width'] = limits['stem_width']
        elif p.get('part_role') == 'calibration' and p.get('connector_view') == 'front_plug_square':
            limits = p['strip']
        s['outer_y']=s['cap_inner_y']+s['cover_thickness']
        s['cup_depth']=s['outer_y']-s['panel_stop_y']
        s['cover_radius']=.75
        s['stem_depth']=s['outer_y']-s['nose_y']
        s['free_slot_width']=2*(p['outer']-trial['tip_thickness'])
        s['seated_spread']=(s['stem_width']-s['free_slot_width'])/2
        s['insertion_spread']=(s.get('detent_width',s['stem_width'])-s['free_slot_width'])/2
        s['expanded_neck_width']=p['neck_width']+2*s['seated_spread']
        s['insertion_neck_width']=p['neck_width']+2*s['insertion_spread']
        hook_span = 2*(p['outer']+p['hook_projection']+s['insertion_spread'])
        hook_gap = s['cavity_width'] - hook_span
        hook_fit = (hook_gap >= -limits['max_hook_interference_mm']-1e-6
                    if 'max_hook_interference_mm' in limits else hook_gap > 0)
        trial_only = (p.get('part_role')=='staggered_fit_coupon' and
                      p.get('connector_view')=='front_plug_square' and 2.1<=s['stem_width']<=3.1)
        if trial_only:
            # These include deliberately loose gauges and tight interference trials.
            limits = dict(max_receiver_interference_mm=.3)
        if not ((trial_only or 0<s['seated_spread']) and s['seated_spread']<=s['insertion_spread'] and
                s['insertion_neck_width']<=p['receiver_hole_width']+limits.get('max_receiver_interference_mm', 0)+1e-6 and
                s['panel_stop_y']>=p['panel_thickness'] and s['cap_inner_y']>trial['tip_y'] and
                hook_fit and
                s['cavity_height']>p['tongue_height'] and
                p['upper_support_height']>p['receiver_hole_height']):
            raise ValueError('Front cap needs room to spread, clear the hooks and support above the hole')
        if 'cover_offset_y' in s:
            s['minimum_rim_wall']=min((s['cover_width']-s['cavity_width'])/2,
                s['cover_height']/2-abs(s['cover_offset_y'])-s['cavity_height']/2)
            if s['minimum_rim_wall']<.5:
                raise ValueError('Offset cover needs at least 0.5 mm of rim around the unchanged hook cavity')
    s = p['screw']
    s['nut_depth'] = oobb.gv('nut_depth_m3','3dpr')
    s['nut_radius'] = oobb.gv('nut_radius_m3','3dpr')
    s['bore_radius'] = oobb.gv('hole_radius_m3','3dpr')
    s['projection_after_nut'] = s['length']-s['flange_size'][2]-p['panel_thickness']-s['nut_near']-s['nut_depth']
    if s['projection_after_nut'] < 1 or s['guide_depth'] >= p['panel_thickness']:
        raise ValueError('V210 screw must pass the nut and the adapter must seat on its flange')
    if 'beam_receiver_depth' in s:
        if (not all(isinstance(s[k],(int,float)) and math.isfinite(s[k]) and s[k]>0
                    for k in ['beam_receiver_depth','guide_depth','mating_clearance','beam_guide_width','beam_guide_height']) or
            abs(s['beam_receiver_depth']-p['panel_thickness']/2)>1e-6 or
            abs(s['guide_depth']-p['panel_thickness']/2)>1e-6 or
            not 0<s['mating_clearance']<.5 or
            s['beam_guide_width']>=p['receiver_hole_width'] or
            s['beam_guide_height']>=p['receiver_hole_height']):
            raise ValueError('Screw receiver needs equal half-depth ends, positive clearance and guides inside the hole')
        s['beam_engagement']=s['beam_receiver_depth']-s['mating_clearance']/2
        s['adapter_engagement']=s['guide_depth']-s['mating_clearance']/2
    return p


def draw_component(thing, **kwargs):
    """Solid envelopes here; every removal lives in the V210 container cutout."""
    import working_scad_container_cutout as cuts
    p = component_parameters(**kwargs)
    view = p.get('connector_view','clips')
    origin = p.get('pos',[0,0,0])

    def place(sub, shift=(0,0,0), rot=(0,0,0)):
        thing['components'].append(dict(type='rotation',typetype='positive',rot=list(rot),
            pos=[origin[i]+shift[i] for i in range(3)],objects=sub['components']))

    def clip(t, shift=(0,0,0)):
        sub = oobb.get_default_thing(type='short_clip')
        oobb.append_full(sub, **dict(p,type='positive',shape='cube',m='',
            size=[p['grip_width'],p['grip_length']+t['tip_y'],p['tongue_height']],
            pos=[-p['grip_width']/2,-p['grip_length'],0]))
        cuts.cut([0,0,0],sub,**dict(p,
            component=('drop_loop' if t.get('technique')=='drop_loop' else 'clip'),trial=t))
        if p.get('front_plug_test'):
            body=oobb.get_default_thing(type='upper_supported_clip')
            body['components'].append(dict(type='rotation',typetype='positive',rot=[0,0,0],pos=[0,0,0],objects=sub['components']))
            for side in [-1,1]:
                x=p['outer']+p['outer_release_width']+.05 if side==1 else -p['grip_width']/2
                oobb.append_full(body,**dict(p,type='positive',shape='cube',m='',
                    size=[p['outer_strip_width']-.05,p['grip_length'],p['upper_support_height']-p['tongue_height']+.05],
                    pos=[x,-p['grip_length'],p['tongue_height']-.05]))
            grip=oobb.get_default_thing(type='tall_rear_grip')
            oobb.append_full(grip,**dict(p,type='positive',shape='cube',m='',
                size=[p['grip_width'],p['grip_length']+p['spring_root_y']-.5,p['upper_support_height']-p['tongue_height']+.05],
                pos=[-p['grip_width']/2,-p['grip_length'],p['tongue_height']-.05]))
            cuts.cut([0,0,0],grip,**dict(p,component='front_upper_support',trial=t))
            body['components'].append(dict(type='rotation',typetype='positive',rot=[0,0,0],pos=[0,0,0],objects=grip['components']))
            sub=body
        place(sub,shift)

    def front_cap(shift=(0,0,0)):
        s=p['front_plug'];body=oobb.get_default_thing(type='front_cover_cup')
        oobb.append_full(body,**dict(p,type='positive',shape='rounded_rectangle',m='',
            size=[s['cover_width'],s['cover_height'],s['cup_depth']],radius=s['cover_radius'],
            pos=[0,s.get('cover_offset_y',0),0]))
        cuts.cut([0,0,0],body,**dict(p,component='front_cap_cup'))
        stem=oobb.get_default_thing(type='spreader_stem')
        oobb.append_full(stem,**dict(p,type='positive',shape='cube',m='',
            size=[s.get('detent_width',s['stem_width'])+.2,s['stem_height'],s['stem_depth']-s['cover_thickness']+.05],
            pos=[-(s.get('detent_width',s['stem_width'])+.2)/2,-s['stem_height']/2,s['cover_thickness']-.05]))
        cuts.cut([0,0,0],stem,**dict(p,component='front_cap_stem'))
        combined=oobb.get_default_thing(type='front_cover_and_stem')
        for part in [body,stem]:
            combined['components'].append(dict(type='rotation',typetype='positive',rot=[0,0,0],pos=[0,0,0],objects=part['components']))
        place(combined,shift)

    if view in ['front_plug','front_plug_square',LASER_CAP]:
        if view != 'front_plug':p['front_plug']['corner_reliefs']=[]
        front_cap();count=1
    elif view.startswith('sample_'):
        clip(next(t for t in p['trials'] if t['sample_number']==int(view.split('_')[-1])))
        count = 1
    elif view.startswith('receiver'):
        thick = p.get('receiver_print_thickness',p['panel_thickness'])
        sub = oobb.get_default_thing(type='receiver_card')
        oobb.append_full(sub,**dict(p,type='positive',shape='rounded_rectangle',m='',
            size=[*p['receiver_size'],thick],radius=2,pos=[0,0,0]))
        cuts.cut([0,0,0],sub,**dict(p,
            component='receiver',receiver_print_thickness=thick))
        place(sub)
        count = 1
    elif view in ['screw_beam','screw_adapter','screw_test']:
        s=p['screw']
        if view != 'screw_adapter':
            sub=oobb.get_default_thing(type='screw_beam_end')
            oobb.append_full(sub,**dict(p,type='positive',shape='cube',m='',
                size=[p['grip_width'],p['grip_length'],s['end_height']],
                pos=[-p['grip_width']/2,-p['grip_length'],s['axis_height']-s['end_height']/2]))
            cuts.cut([0,0,0],sub,**dict(p,component='screw_beam'))
            # Beam long side on the bed; axial bore and side-loading nut match V6.
            place(sub,[0,0,s['end_height']/2-s['axis_height']])
        if view != 'screw_beam':
            sub=oobb.get_default_thing(type='external_adapter')
            depth=s.get('adapter_engagement',s['guide_depth'])
            oobb.append_full(sub,**dict(p,type='positive',shape='rounded_rectangle',m='',
                size=s['flange_size'],radius=.75,pos=[s.get('flange_offset_x',0),0,0]))
            oobb.append_full(sub,**dict(p,type='positive',shape='cube',m='',
                size=[s['guide_width'],s['guide_height'],depth+.05],
                pos=[-s['guide_width']/2,-s['guide_height']/2,s['flange_size'][2]-.05]))
            cuts.cut([0,0,0],sub,**dict(p,component='screw_adapter'))
            place(sub,[20,0,0] if view=='screw_test' else [0,0,0])
        count = 2 if view=='screw_test' else 1
    else:
        raise ValueError('Unknown V210 view '+view)
    thing['ai_design']=dict(style='ai_version_210',part_role='connector_test',view=view,
        expected_bodies=count,experimental=True,material='PETG / 3 mm MDF',
        physical_fit='Awaiting numbered sample feedback')

def full_depth_beam(adapter, **kwargs):
    """Original 197 mm beam and cap for a direct 6 mm face or a spaced 3 mm face."""
    face = frame_parameters(**kwargs)
    stack = adapter["original_panel_mm"]
    depth = stack - face["panel_thickness"]
    cap = face["front_plug"]
    original = dict(kwargs, panel_thickness=stack, spring_root_y=face["spring_root_y"] + depth,
                    screw=dict(face["screw"], guide_depth=stack/2, beam_receiver_depth=stack/2),
                    front_plug=dict(cap, stem_width=adapter["stem_width_mm"],
                                    panel_stop_y=cap["panel_stop_y"] + depth,
                                    cap_inner_y=cap["cap_inner_y"] + depth))
    if frame_parameters(**original)["rail_length"] != adapter["original_span_mm"]:
        raise ValueError("Unexpected full-depth beam span")
    return original


def frame_parameters(**kwargs):
    p=component_parameters(**kwargs)
    q=dict(p["frame_definition"],plate_thickness=p["panel_thickness"])
    q["bank_depth"]=p["container_dimensions_mm"]["depth"]+q["depth_clearance"]
    import math
    reduction=p.get('beam_depth_reduction_per_end',
        V210_BEAM_DEPTH_REDUCTION_PER_END if p.get('beam_revision')=='side_printed_runner' else 0)
    if (isinstance(reduction,bool) or not isinstance(reduction,(int,float)) or
        not math.isfinite(reduction) or reduction<0):
        raise ValueError('beam_depth_reduction_per_end must be finite and nonnegative')
    p['beam_depth_reduction_per_end']=reduction
    q['bank_depth']-=reduction
    q['assembled_depth']=2*q['bank_depth']+q['middle_stop_thickness']
    # Seat the beams against both inside faces while keeping the outside depth fixed.
    q['rail_length']=q['assembled_depth']-2*q['plate_thickness']
    q['middle_stop_z']=q['rail_length']/2
    # Preserve a solid centre and both complete end mechanisms.
    minimum_span=2*max(p['grip_length'],p.get('side_runner',{}).get('end_length',0),
                       p['beam_end_length']+p['beam_transition_length'])+q['middle_stop_thickness']
    if q['rail_length']<=minimum_span:
        raise ValueError('Beam depth reduction leaves insufficient span for ends and centre stop')
    p['frame']=q
    p['rail_length']=q['rail_length']
    if p['screw']['guide_width']>=p['receiver_hole_width'] or p['screw']['guide_height']>=p['receiver_hole_height']:
        raise ValueError('Screw guides must pass through the common receiver')
    p['screw']['running_height']=p['beam_running_height']+p['screw']['axis_height']-p['tongue_height']/2
    if not p.get('screw_beam_drop_in'):
        raise ValueError('Screw beams must replace snap beams at the same receiver')
    w=p['beam_lightening'];half=p['rail_length']/2
    slot_length=half-w['centre_land']/2-w['end_land']
    if (not all(isinstance(v,(int,float)) and v>0 for v in w.values()) or
        p['grip_width']-w['width']<6 or w['width']<2*w['radius'] or
        slot_length<2*w['radius'] or w['end_land']<p['beam_end_length']+p['beam_transition_length'] or
        w['centre_land']<q['middle_stop_thickness']+8):
        raise ValueError('Beam windows need solid ends, 3 mm side rails and a supported centre stop')
    p['beam_windows']=[dict(width=w['width'],length=slot_length,radius=w['radius'],
        y=-d) for d in [(w['end_land']+half-w['centre_land']/2)/2,
                        (half+w['centre_land']/2+p['rail_length']-w['end_land'])/2]]
    if p.get('beam_revision')=='side_printed_runner':
        r=p['side_runner']
        import math
        if (not all(isinstance(v,(int,float)) and math.isfinite(v) for v in r.values()) or
            r['thickness']<=0 or r['thickness']>=p['beam_running_height']-p['tongue_height']/2 or
            abs(r['offset_x']-r['width']/2-r['bed_x'])>1e-6 or
            abs(r['bed_x']+p['tongue_height']/2)>1e-6 or r['clip_rotation_y']!=90 or
            r['width']<=0 or r['bed_x']+r['width']>p['grip_width']/2 or
            r['runner_end_clearance']<=0 or r['runner_end_clearance']>=1 or
            r['stop_min_x']<r['bed_x'] or r['stop_max_x']<=r['stop_min_x'] or
            r['stop_max_x']>q['middle_stop_width']/2 or
            r.get('stop_height',1)<=0 or
            r['end_length']<p['screw']['nut_near']+p['screw']['nut_depth']+1.5 or
            p['grip_length']<abs(p['spring_root_y'])+4):
            raise ValueError('Side runner needs a common bed plane, joined ends and retained nut walls')
        p['beam_windows']=[]
    return p


def beam_to_frame(p, mount, kind):
    """Place a manufacturing beam at an existing face receiver."""
    axis=p['tongue_height']/2 if kind=='snap_beam' else p['screw']['axis_height']
    if p.get('beam_revision')=='side_printed_runner':
        return [[0,0,-1,mount['x']-p['side_runner']['bed_x']],
                [1,0,0,mount['hole_y']+axis],
                [0,-1,0,p['panel_thickness']],[0,0,0,1]]
    return [[-1,0,0,mount['x']],[0,0,-1,mount['hole_y']+axis],
            [0,-1,0,p['panel_thickness']],[0,0,0,1]]


def external_part_rotation(p,kind,rear=False):
    if kind=='snap_beam':
        turn=90 if p.get('beam_revision')=='side_printed_runner' else 0
        return [0,180,turn] if rear else [0,0,turn]
    if rear:
        return [180,0,0] if p.get('finishing_revision') else [0,180,0]
    return [0,0,0]


def draw_frame(thing,**kwargs):
    """Selected V210 unit; compose unchanged short clips onto full-length beams."""
    import working_scad_container_cutout as cuts
    p=frame_parameters(**kwargs);q=p['frame'];length=p['rail_length']
    view=p.get('connector_view','snap_beam');origin=p.pop('pos',[0,0,0])
    def place(part,shift=(0,0,0),rot=(0,0,0),target=thing):
        target['components'].append(dict(type='rotation',typetype='positive',rot=list(rot),
            pos=[origin[i]+shift[i] if target is thing else shift[i] for i in range(3)],objects=part['components']))
    def single(name,seated=False):
        sub=oobb.get_default_thing(type='selected_component')
        draw_component(sub,**dict(p,connector_design='through_panel',part_role='connector_test',
            connector_view=name,suppress_markings=True,seated_clip=seated,
            seated_visual_clearance=.001 if seated else 0))
        return sub
    def snap(seated=False):
        return side_beam(True,seated)
    def screw():
        return side_beam(False)
    def side_beam(is_snap,seated=False):
        # Native service coordinates: X across drawers, -Y along the beam,
        # Z up. The print transform below puts X=bed_x on the plate.
        r=p['side_runner'];s=p['screw']
        axis=p['tongue_height']/2 if is_snap else s['axis_height']
        roof=axis+p['beam_running_height']-p['tongue_height']/2
        body=oobb.get_default_thing(type='thin_runner')
        extension = p.get("laser_runner_extension",0)
        oobb.append_full(body,type='positive',shape='cube',m='',
            size=[r['width']+extension,length-2*r['runner_end_clearance'],r['thickness']],
            pos=[r['bed_x'],-length+r['runner_end_clearance'],roof-r['thickness']])
        if is_snap:
            end=single('sample_71',seated)
            turned=oobb.get_default_thing(type='turned_snap')
            place(end,[-axis,0,axis],[0,r['clip_rotation_y'],0],target=turned)
            place(turned,target=body)
            place(end,[-axis,-length,axis],[180,-90,0],target=body)
        else:
            for rear in [False,True]:
                end=oobb.get_default_thing(type='explicit_nut_boss')
                oobb.append_full(end,type='positive',shape='cube',m='',
                    size=[r['width'],r['end_length'],s['end_height']],
                    pos=[r['bed_x'],-r['end_length'],axis-s['end_height']/2])
                if 'beam_engagement' in s:
                    oobb.append_full(end,type='positive',shape='cube',m='',
                        size=[s['beam_guide_width'],s['beam_engagement']+.05,s['beam_guide_height']],
                        pos=[-s['beam_guide_width']/2,-.05,axis-s['beam_guide_height']/2])
                cuts.cut([0,0,0],end,**dict(p,component='screw_beam'))
                if rear:
                    place(end,[0,-length,2*axis],[180,0,0],target=body)
                else:place(end,target=body)
        if 'stop_height' in r:
            stop_bottom=roof-.05;stop_height=r['stop_height']+.05
        else:
            stop_bottom=axis-r['stop_below_axis'];stop_height=roof-stop_bottom
        oobb.append_full(body,type='positive',shape='cube',m='',
            size=[r['stop_max_x']+extension-r['stop_min_x'],q['middle_stop_thickness'],stop_height],
            pos=[r['stop_min_x'],-length/2-q['middle_stop_thickness']/2,stop_bottom])
        printed=oobb.get_default_thing(type='side_printed_beam')
        place(body,[0,0,-r['bed_x']],[0,-90,0],target=printed)
        return printed
    if view == "snap_beam":
        part = snap(p.get("seated_clip", False))
    elif view == "screw_beam":
        part = screw()
    else:
        raise ValueError(f"Unknown beam view {view}")
    place(part)
    thing["ai_design"] = dict(style="ai_version_210",part_role="joiner_beam",view=view,expected_bodies=1)


def main(**kwargs):
    from manufacturing import generate
    generate(**kwargs)

BEAM_JOINT_SOLIDS = """
module plate_outline(bounds) {
  r=2;
  offset(r=r) translate([bounds[0]+r,bounds[1]+r])
    square([bounds[2]-bounds[0]-2*r,bounds[3]-bounds[1]-2*r]);
}
module beam_joint(holes,bounds,wood=[],access=[]) {
  union(){
    for(p=holes) translate(p) intersection(){
      native_adapter();
      cylinder(r=4,h=12);
    }
    difference(){
      linear_extrude(tie_t) union(){
        plate_outline(bounds);
        for(p=holes) hull(){
          translate(p) circle(r=4.1);
          translate([p[0]+(p[0]==0 ? 3 : -3),p[1]]) circle(r=4.1);
        }
      }
      joint_bores(holes,wood,access);
    }
  }
}
"""


def array_laser_solid(drawing, thickness):
    return f'linear_extrude(height={thickness:g}) import("{drawing}", layer="CUT");\n'

def laser_face_profile(p):
    from shapely.geometry import Polygon, box
    from drawer_layout import FACE
    from working_scad_container_cutout import array_cuts, corner_clearance
    margin = p["stock"]+p["settings"]["clearance"]
    outer = box(margin,margin,p["W"]-margin,p["H"]-margin)
    for notch in corner_clearance(p):
        outer = outer.difference(notch)
    holes = list(array_cuts(p,FACE))
    result = Polygon(outer.exterior.coords, [v.exterior.coords for v in holes])
    if not result.is_valid or result.minimum_clearance < .001:
        raise ValueError("A cut touches the edge or another opening.")
    return result


def pattern(kind, inset, pitch=0, plywood=12):
    across = round(2 * inset, 5)
    vertical = kind in {"edge_upright", "tee4", "plywood_double"}
    paired_columns = kind in {"edge_across", "tee4"}
    to_wood = kind in {"plywood_joint", "plywood_double"}
    if vertical and pitch <= 0:
        raise ValueError("Vertical joints need the centre distance between tiers")
    height = pitch if vertical else 0
    holes = [
        [x, y]
        for x in ([0, across] if paired_columns else [0])
        for y in ([0, height] if vertical else [0])
    ]
    wood = [round(inset + plywood / 2, 5), height / 2] if to_wood else []
    # Leave the drawer-side edge inside the face margin. Local bosses surround each screw.
    right = inset
    if to_wood:
        right += plywood
    elif paired_columns:
        right = across + 0.9
    end = 3.9 if vertical else 7.2
    return holes, [-0.9, -end, right, height + end], wood


def cap_geometry(inset, distance, t, top, corner=False, side_gap=0):
    sign = -1 if top else 1
    outer = sign * (distance + t)
    holes = [[0, 0]] if corner else [[0, 0], [2 * inset, 0]]
    x_edge = inset + side_gap + t if corner else 2 * inset + 0.9
    pilot_x = x_edge - t / 2 if corner else inset
    bounds = [-0.9, min(outer, -3.9), x_edge, max(outer, 3.9)]
    wood = [pilot_x, sign * (distance + t / 2)]
    return holes, bounds, wood


def laser_bracket_shapes(p):

    shapes = {}
    for plate in p["plates"]:
        side = plate["side"]
        if side in p["cap_insets"]:
            shape = cap_geometry(p["inset"], p["cap_insets"][side], p["stock"], side=="top")
        else:
            pitch = p["upright_pitch"] or 0
            shape = pattern("plywood_double" if pitch else "plywood_joint",
                            p["inset"], round(pitch,5), p["stock"])
        shapes[plate["part"]] = shape
    return shapes


def laser_hardware(p, back=False):
    """Return the installed rigid poses in front-elevation coordinates."""
    from working_oomp_populate import JOINT_PLATE_MM
    z = p["depth"] if back else 0
    sign = -1 if back else 1
    for corner in p["corners"]:
        a,b = ((1,0),(0,1),(-1,0),(0,-1))[corner["turn"]//90]
        u,v = (a,-b) if not back else (-b,a)
        w,t = (b,a) if not back else (a,b)
        yield "corner_l_mirror" if back else "corner_l", [
            [u,v,0,corner["x"]],[w,t,0,corner["y"]],[0,0,sign,z-sign*p["bracket"]["plate"]]]
    for plate in p["plates"]:
        cap = plate["side"] in p["cap_insets"]
        flip = back if cap else plate["side"] == "left"
        sx = -1 if flip else 1
        sy = sign*sx
        x,y = plate["holes"][-1 if (sx if cap else sy)<0 else 0]
        yield plate["part"], [[sx,0,0,x],[0,sy,0,y],[0,0,sign,z-sign*JOINT_PLATE_MM]]


def shared_snap_beam(host,beam):
    """Widen the running surface and centre stop, leaving both V210 snaps on the bed."""
    part = oobb.get_default_thing(type="drawer_unit_v210")
    draw_frame(part,**dict(host,laser_runner_extension=beam["extension_mm"],connector_view="snap_beam"))
    return part


def laser_beam_pose(params,m):
    import numpy as np
    kind = "screw_beam" if m["screw"] else "snap_beam"
    origin = beam_to_frame(params,dict(x=0,hole_y=0),kind)
    a,b = {0:(1,0),90:(0,1),-90:(0,-1)}[m.get("turn",0)]
    pose = np.array([[a,-b,0,m["x"]],[b,a,0,m["y"]],[0,0,1,0]]) @ origin
    if m.get("reverse"):
        # Swap the identical ends so the left screw rail extends inwards.
        pose[0] *= -1
        pose[0,3] += 2*m["x"]
        pose[2] *= -1
        pose[2,3] += params["frame"]["assembled_depth"]
    return ("wide_"+kind if m.get("extension") else kind), pose.tolist()


def laser_joint(folder, p, export):
    """Reuse the V210 guided M3 adapters with a straight OOBB M6 plywood bore."""
    from manufacturing import write_solid, openscad
    from working_oomp_populate import JOINT_PLATE_MM
    from working_scad_container_cutout import M6_JOINT_CUTS, plywood_m6
    from drawer_layout import COMP, ROOT
    from tempfile import TemporaryDirectory
    from pathlib import Path
    import json
    beam = oobb.get_default_thing(type="laser_beam_adapter")
    inputs = copy.deepcopy(COMP)
    inputs["screw"]["flange_size"][2] = JOINT_PLATE_MM
    draw_component(beam,**dict(inputs,connector_view="screw_adapter"))
    drill = oobb.get_default_thing(type="m6_tool")
    plywood_m6(drill,[0,0],JOINT_PLATE_MM)
    sources = {}
    with TemporaryDirectory() as tmp:
        common = f"$fn=64; tie_t={JOINT_PLATE_MM};\n"
        for name, obj in (("native_adapter",beam),("m6_tool",drill)):
            write_solid(Path(tmp),name,obj,False)
            common += "module "+name+"(){\n"+(Path(tmp)/(name+".scad")).read_text()+"\n}\n"
    for name,shape in laser_bracket_shapes(p).items():
        args = ",".join(json.dumps(v) for v in shape)
        sources[name] = common+M6_JOINT_CUTS+BEAM_JOINT_SOLIDS+f"\nbeam_joint({args});\n"
    for name in ("corner_l","corner_l_mirror"):
        sources[name] = (ROOT/"source_file"/"laser_brackets"/(name+".scad")).read_text()
    for name,text in sources.items():
        source = folder/(name+".scad")
        source.write_text(text)
        if export:
            openscad(source,source.with_suffix(".stl"),"--export-format=binstl")
    return sources


def laser_assembly(folder,p,profile,sources,export=False):
    """Self-contained OpenSCAD preview of the cut sheets, boards, beams and hardware."""
    from working_oomp_populate import beam_interface
    from manufacturing import draw_view, write_solid
    from tempfile import TemporaryDirectory
    from pathlib import Path
    import json
    host = beam_interface()
    params = frame_parameters(**host)
    if params["frame"]["assembled_depth"] != p["depth"]:
        raise ValueError("The V210 beam span must seat on both laser faces.")
    with TemporaryDirectory() as tmp:
        cap = oobb.get_default_thing(type=LASER_CAP)
        draw_component(cap,**dict(params,connector_view=LASER_CAP))
        write_solid(folder,LASER_CAP,cap,export)
        sources[LASER_CAP] = (folder/(LASER_CAP+".scad")).read_text()
        for name in ("screw_beam","snap_beam"):
            # Publish the relaxed part. Only the installed preview seats the hooks.
            draw_view(folder,name,host,export)
            draw_view(Path(tmp),name,dict(host,seated_clip=True),False)
            sources[name] = (Path(tmp)/(name+".scad")).read_text()
        for name,extension in (("snap_beam",p["runner_extension"]),("screw_beam",p["screw_extension"])):
            if not extension:
                continue
            wide = dict(host,laser_runner_extension=extension,connector_view=name)
            part = "wide_"+name
            beam = oobb.get_default_thing(type="drawer_unit_v210")
            draw_frame(beam,**wide)
            write_solid(folder,part,beam,export)
            if name=="snap_beam":
                draw_view(Path(tmp),name,dict(wide,seated_clip=True),False)
                sources[part] = (Path(tmp)/(name+".scad")).read_text()
            else:
                sources[part] = (folder/(part+".scad")).read_text()
    points,paths = [],[]
    for ring in (profile.exterior,*profile.interiors):
        start = len(points)
        points.extend(list(ring.coords)[:-1])
        paths.append(list(range(start,len(points))))
    sources["sheet"] = f'linear_extrude({p["panel"]}) polygon({json.dumps(points)},{json.dumps(paths)});'
    lines = ["// Assembled view in mm. Use face.dxf for cutting."]
    for name,src in sources.items():
        lines.append("module "+name+"(){\n"+src+"\n}")
    lines.append('rotate([-90,0,0]) {')
    for v in p["boards"]:
        lines.append(f'color("#E3BD88") translate([{v["x"]},{v["y"]},0]) cube([{v["w"]},{v["h"]},{p["depth"]}]);')
    for back in (False,True):
        z = p["depth"]-p["panel"] if back else 0
        lines.append(f'color("#00B1B7") translate([0,0,{z}]) sheet();')
        for name,pose in laser_hardware(p,back):
            colour = "#121212" if name.startswith("corner") else "#285473"
            lines.append(f'color("{colour}") multmatrix({pose}) {name}();')
    for mount in p["mounts"]:
        name,pose = laser_beam_pose(params,mount)
        lines.append(f'color("#FEC601") multmatrix({pose}) {name}();')
        if not mount["screw"]:
            protrusion = params["front_plug"]["outer_y"]-p["panel"]
            for back in (False,True):
                z = p["depth"]+protrusion if back else -protrusion
                turn = external_part_rotation(params,"snap_beam",back)
                lines.append(f'color("#F8FAF9") translate([{mount["x"]},{mount["y"]},{z}]) rotate({turn}) {LASER_CAP}();')
    lines.append("}")
    (folder/"assembly.scad").write_text("\n".join(lines)+"\n")


def staggered_plug(host, spec, stem, trial=False):
    """A larger, flat square cup with the original hook pocket and nose."""
    params = dict(host,connector_view="front_plug_square",
                  front_plug=dict(host["front_plug"],stem_width=stem,
                                  cover_width=spec["cover"],cover_height=spec["cover"]))
    if trial:
        params["part_role"]="staggered_fit_coupon"
    plug = oobb.get_default_thing(type="staggered_plug")
    draw_component(plug,**params)
    return plug,component_parameters(**params)["front_plug"]


def staggered_profile(record):
    """Uniform sheets alternate in Z by column. All three share the same row lattice."""
    from shapely import unary_union
    from shapely.geometry import box,Polygon
    from shapely.affinity import translate,rotate
    from working_scad_container_cutout import staggered_voids
    s = record["module"]
    a = s["pad_width"]/2
    seam = s["seam"]
    step = s["row"]
    blanks,centres,keys = [],[],[]
    if record["kind"]=="panel":
        width,height = s["repeat"]
        # Adjacent columns occupy opposite Z planes. Carry each rail across
        # the seam to within lip_clearance of the other column's opening.
        reach = s["column_gap"]/2 - s["lip_clearance"]
        if not 0 < reach < s["column_gap"]/2:
            raise ValueError("The rail must overlap without entering the adjacent lip")
        blanks.append(box(-reach,seam/2,width+reach,height-seam/2))
        head,neck = s["key_head"]/2,s["key_neck"]/2
        shoulder,depth = s["key_shoulder"],s["key_depth"]
        for x in (0,width):
            # The next panel keys into the foot of the pad below the square.
            # The last few mm of each key sit under the beam's flat cover.
            key = Polygon([(-head,-depth),(head,-depth),(neck,-shoulder),
                           (neck,1),(-neck,1),(-neck,-shoulder)])
            blanks.append(translate(key,x,0))
            keys.append(translate(key,x,height))
            for i in range(s["rows"]):
                y = s["cy"] + i*step
                blanks.append(box(x-a,y-a,x+a,(i+1)*step-seam/2))
                centres.append((x+s["shift"],y))
    else:
        for i in range(record["seats"]):
            y = i*step
            blanks.append(box(-a,y-a,a,y+a))
            centres.append((s["shift"],y))
        if record["seats"]>1:
            # Spine runs outside the lip. Turn the strip over for the far edge.
            blanks.append(box(-a,0,s["shift"]-s["spine_inset"],y))
    profile = unary_union(blanks).difference(unary_union(list(staggered_voids(s,centres,keys))))
    if profile.geom_type!="Polygon" or not profile.is_valid or profile.is_empty:
        raise ValueError(f"Disconnected staggered part {record['variant']}")
    if record.get("angle"):
        profile = rotate(profile,record["angle"],origin=(0,0))
    return profile,centres


def staggered_source(body, height, copies):
    """Keep the production solid standalone and reference it from the stack."""
    source = "// Millimetres. One print.\nmodule v210_item() {\n"+body+"\n}\nv210_item();\n"
    stack = f"""copies = {copies};
// Leave at zero for make_layered.bat. Material changes follow absolute Z height.
layer_gap = 0;
use <3dpr.scad>
part_height = {height:g};
assert(copies >= 1 && floor(copies) == copies && layer_gap >= 0);
for (i = [0 : copies - 1])
    translate([0, 0, i * (part_height + layer_gap)]) v210_item();
"""
    return source,stack


def staggered_assembly(placements,profiles,half):
    """A standalone through-view of one face, before inserting beams and caps."""
    lines=["// V210 mixed face, millimetres. Slots alternate by column."]
    for key,profile in profiles.items():
        lines.append(f"module panel_{key}() {{"+flat_print(profile,f"{half:g}")+"}")
    for key,x,y,level,flip in placements:
        colour = ("#00B1B7" if level==0 else "#285473") if key.isdigit() else "#FEC601"
        turn = "mirror([1,0,0]) " if flip else ""
        lines.append(f'color("{colour}") translate([{x:g},{y:g},{level*half:g}]) {turn}panel_{key}();')
    return "\n".join(lines)+"\n"


def flat_print(shape, thickness):
    import json
    points = []
    paths = []
    for ring in (shape.exterior,*shape.interiors):
        first = len(points)
        points.extend([round(a,6),round(b,6)] for a,b in ring.coords[:-1])
        paths.append(list(range(first,len(points))))
    return f"linear_extrude({thickness}) polygon(points={json.dumps(points)},paths={json.dumps(paths)});\n"
