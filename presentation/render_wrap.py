"""Blender CLI scene. Linked meshes use the same transforms as the installed-fit check."""
from pathlib import Path
import json,sys,math,random
import bpy
from mathutils import Matrix,Vector
from math import radians

root=Path(sys.argv[-1])
p=json.loads((root/"assembly.json").read_text())
job=json.loads((root/"render.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=job["samples"]
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.cycles.transparent_max_bounces=5
try:
    devices=bpy.context.preferences.addons["cycles"].preferences
    devices.compute_device_type="OPTIX"
    devices.refresh_devices()
    if any(d.type=="OPTIX" for d in devices.devices):
        for d in devices.devices:
            d.use=d.type=="OPTIX"
        scene.cycles.device="GPU"
except Exception:
    pass
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=94
scene.world=bpy.data.worlds.new("Soft daylight")
scene.world.use_nodes=True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.84,.89,.94,1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.44
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
scene.unit_settings.scale_length=.001
def rgb(v):
    return tuple((i/255)**2.2 for i in v)+(1,)
def material(name,c,rough=.38,metal=0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=rgb(c)
    bs=mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=rgb(c)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metal
    return mat
pal=job["palette"]
mats=dict(teal=material("Teal PLA",[0,177,183]),black=material("PETG",pal["black"]["rgb"]),
          yellow=material("Mounts",pal["yellow"]["rgb"]),graphite=material("Graphite",[39,54,63]),
          steel=material("Steel",[158,171,176],.26,.8),pot=material("Frosted PP",[211,229,226],.32),
          floor=material("Studio sweep",[222,230,228],.73))
bs=mats["pot"].node_tree.nodes.get("Principled BSDF")
bs.inputs['Transmission Weight'].default_value=.32
bs.inputs['IOR'].default_value=1.46
for side in ("top","bottom","left","right"):
    mat=material("Birch • "+side,[225,183,131],.5)
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    coord=nodes.new("ShaderNodeTexCoord")
    scale=nodes.new("ShaderNodeVectorMath")
    scale.operation="MULTIPLY"
    scale.inputs[1].default_value=(2,21,6) if side in ("top","bottom") else (23,2,6)
    tex=nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value=4.2
    tex.inputs["Detail"].default_value=3
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=rgb((167,111,66))
    ramp.color_ramp.elements[1].color=rgb((251,218,161))
    links.new(coord.outputs["Generated"],scale.inputs[0])
    links.new(scale.outputs[0],tex.inputs[0])
    links.new(tex.outputs["Fac"],ramp.inputs[0])
    links.new(ramp.outputs[0],nodes.get("Principled BSDF").inputs["Base Color"])
    mats["ply_"+side]=mat
W,H,D=p["width"],p["height"],p["depth"]
centre=Vector((0,0,H/2))
conv=Matrix(((1,0,0,-W/2),(0,0,1,-D/2),(0,-1,0,H),(0,0,0,1)))
mcache={}
groups={}
def create(name,colour,transform,group,soft=0):
    key=(name,colour)
    if key not in mcache:
        if name.startswith("screw") and name!="screw_beam":
            bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=float(name[5:]),depth=1.5)
        else:
            bpy.ops.wm.stl_import(filepath=str(root/"cad"/(name+".stl")))
        temp=bpy.context.object
        mesh=temp.data
        mesh.materials.append(mats[colour])
        mcache[key]=mesh
        bpy.data.objects.remove(temp,do_unlink=True)
    if group not in groups:
        groups[group]=bpy.data.collections.new(group)
        scene.collection.children.link(groups[group])
    ob=bpy.data.objects.new(name,mcache[key])
    groups[group].objects.link(ob)
    if soft:
        mod=ob.modifiers.new("Light-catching edges","BEVEL")
        mod.width=soft
        mod.segments=2
    ob.matrix_world=transform
    return ob
parts=[]
for it in p["placements"]:
    name=it["name"]
    colour=it["colour"]
    mat=conv@Matrix(it["transform"]+[[0,0,0,1]])
    kind="timber" if name.startswith("ply_") else "rails" if name.endswith("_beam") else it["bank"]
    ob=create(it.get("model",name),name if colour=="ply" else colour,mat,kind,
              .55 if colour=="ply" else .22 if name=="panel" else .12 if name.startswith('mount_') else 0)
    parts.append((ob,kind,name,ob.location.copy()))
    if name.startswith("mount_"):
        create("screw3.0","steel",mat@Matrix.Translation((0,0,.4)),"fixings")
        create("screw3.8","steel",mat@Matrix.Translation(it["wing_screw"])@Matrix.Rotation(math.pi/2,4,'Y'),"fixings")
    if name.startswith("corner"):
        for xy in ((30,0,-.58),(0,30,-.58)):
            create("screw5.2","steel",mat@Matrix.Translation(xy),"fixings")
ox,oy=p["origin"]
c,r=p["grid"]
dx,dy=p["repeat"]
sku=p["settings"]["bin"]
rows=p["settings"]["rows"]
open_h={"209":27,"213":50,"214":93}[sku]
drawers=[]
for rear in (False,True):
    for row in range(rows):
        for col in range(c):
            x=ox+(col+.5)*dx-W/2
            y=(D/2-103+53.5)*(1 if rear else -1)
            z=H-oy-row*(dy/2 if sku=="209" else dy)-15-(open_h-8.7)
            obj=create("pot","pot",Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi if rear else 0,4,"Z"),"drawers")
            drawers.append((obj,rear,row,col,y))
bpy.ops.mesh.primitive_plane_add(size=30000,location=(0,0,-4.35))
floor=bpy.context.object
floor.data.materials.append(mats['floor'])
def light(pos,size,power):
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object
    l.data.energy=power
    l.data.shape="DISK"
    l.data.size=size
    l.rotation_euler=(centre-l.location).to_track_quat("-Z","Y").to_euler()
m=max(W,H,450)
light((-m,-m*1.2,H+m*.9),m*1.45,m*m*34)
light((m*.95,-m*.6,H*.65),m*1.1,m*m*10)
light((m*.15,m,H+m*.6),m,m*m*31)
bpy.ops.object.camera_add()
camera=bpy.context.object
scene.camera=camera
camera.data.type="ORTHO"
camera.data.clip_end=40000
camera.data.clip_start=1
def shot(name,vector,span,target=centre):
    camera.location=target+Vector(vector).normalized()*max(3500,4*m)
    camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale=span
    scene.render.resolution_x=1500
    scene.render.resolution_y=1250
    scene.render.resolution_percentage=100
    scene.render.filepath=str(root/(name+".jpg"))
    if name=="studio":
        bpy.ops.wm.save_as_mainfile(filepath=str(root/"assembly.blend"),compress=True)
    bpy.ops.render.render(write_still=True)
def populate(side):
    for ob,rear,row,col,y in drawers:
        ob.hide_render=side is None
        opened=(row,col) in {(min(1,rows-1),max(0,c-2)),(max(0,rows-2),min(1,c-1))}
        ob.location.y=y+((1 if rear else -1)*64 if opened and rear==side else 0)
span=max(W+180,H*1.27+160)
populate(False)
shot("studio",(.53,-1,.39),span)
populate(True)
shot("reverse",(-.53,1,.31),span)
populate(None)
shot("skeleton",(-.29,-1,.23),span)
shot("detail",(-.48,-1,.46),195,Vector((-W/2+46,-D/2+12,H-61)))
groups["fixings"].hide_render=True
for ob,kind,name,orig in parts:
    if kind=="front":ob.location.y-=140
    if kind=="rear":ob.location.y+=140
    if kind=="timber":
        ob.location+=Vector(dict(ply_top=(0,0,85),ply_bottom=(0,0,-85),ply_left=(-95,0,0),ply_right=(95,0,0))[name])
floor.location.z-=100
shot("exploded",(.97,-1,.55),max(W+H*.22+610,H*1.46+440))
