"""Contact print of the actual render files, booklet pages and printable meshes."""
from pathlib import Path
import math
import fitz
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont, ImageOps

INK="#142F39"
TEAL="#007E80"
PAPER="#E6EFED"
FONTS=Path("C:/Windows/Fonts")


def preview(path, rgb):
    mesh=trimesh.load_mesh(path)
    if mesh.extents[1]>mesh.extents[0]*1.25:
        mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1]))
    for theta,axis in ((-.33,[0,0,1]),(-.71,[1,0,0])):
        mesh.apply_transform(trimesh.transformations.rotation_matrix(theta,axis))
    verts=mesh.vertices
    xy=verts[:,:2]*[1,-1]
    xy-=xy.min(axis=0)
    size=np.array([740,364])
    xy*=min((size-36)/np.maximum(.01,xy.max(axis=0)))
    xy+=(size-xy.max(axis=0))/2
    im=Image.new("RGB",tuple(size),"white")
    drawer=ImageDraw.Draw(im)
    normals=mesh.face_normals
    colours=np.clip(np.array(rgb)[None,:]*(.76+.44*(normals@[-.4,.25,.85])[:,None]),0,255).astype(int)
    for face in np.argsort(mesh.triangles_center[:,2]):
        if normals[face,2]>0:
            drawer.polygon(xy[mesh.faces[face]].flatten().tolist(),fill=tuple(colours[face]))
    return im.resize((370,182),Image.Resampling.LANCZOS)


def contact(folder,p,book):
    parts=list(p["bom"])
    height=1330+math.ceil(len(parts)/5)*246
    img=Image.new("RGB",(2000,height),PAPER)
    draw=ImageDraw.Draw(img)
    def label(x,y,text,size=24,colour=INK,mono=False):
        font=ImageFont.truetype(str(FONTS/("consola.ttf" if mono else "arialbd.ttf")),size)
        draw.text((x,y),text,font=font,fill=colour)
    s=p["settings"]
    draw.rectangle((0,0,2000,120),fill=INK)
    label(35,20,s["name"],42 if len(s["name"])<30 else 32,"white")
    label(36,77,f'SYSTEMPAK {s["bin"]}   /   {s["columns"]} × {s["rows"]} PER FACE   /   {p["count"]} POTS   /   {p["width"]:g} × {p["height"]:g} × 209 MM',23,"#95E0D6",True)
    label(1562,36,"OOBB   /   V210",38,"white")
    def photo(name,x,y,w,h,title):
        with Image.open(folder/(name+".jpg")) as im:
            img.paste(ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS),(x,y))
        label(x,y+h+8,title,23)
    photo("studio",35,148,858,715,"01   Front bank")
    for i,(key,name) in enumerate((("skeleton","Beam layout"),("exploded","Assembly order"),("detail","Corner and returns"),("reverse","Rear bank"))):
        x=919+528*(i%2)
        y=148+385*(i//2)
        # Fit the whole render inside a wide card.
        with Image.open(folder/(key+".jpg")) as im:
            scaled=ImageOps.contain(im,(505,330),method=Image.Resampling.LANCZOS)
            img.paste(scaled,(x+(505-scaled.width)//2,y))
        label(x+55,y+338,f"0{i+2}   "+name,22)
    draw.line((35,928,1965,928),fill=TEAL,width=3)
    for i,(page,title) in enumerate(((0,"Booklet"),(1,"Hardware"),(2,"Print list"),(3,"Cut sheet"),(4,"Drilling map"),(5,"Section"),(6,"Front layout"),(11,"File index"))):
        pix=book[page].get_pixmap(matrix=fitz.Matrix(.34,.34),alpha=False)
        x=35+i*246
        img.paste(Image.frombytes("RGB",(pix.width,pix.height),pix.samples),(x,949))
        label(x,1243,title,21)
    draw.line((35,1291,1965,1291),fill=TEAL,width=3)
    for i,key in enumerate(parts):
        x=35+390*(i%5)
        y=1312+246*(i//5)
        rgb=(0,157,161) if key.startswith(("panel","edge")) else (64,82,89) if key.endswith("beam") or key=="plug" else (230,163,20)
        img.paste(preview(folder/"cad"/(key+".stl"),rgb),(x,y))
        label(x,y+190,key.replace("_"," "),22)
        label(x+290,y+191,f'× {p["bom"][key]}',21,TEAL,True)
    if len(parts)%5 in (1,2,3):
        x=35+390*(len(parts)%5)
        y=1312+246*(len(parts)//5)
        draw.rectangle((x,y,1965,y+182),fill=INK)
        label(x+24,y+18,"PRINT QUANTITIES   /   BOTH BANKS",24,"#95E0D6",True)
        label(x+24,y+62,f'{sum(p["bom"].values())} printed parts   +   4 plywood boards',28,"white")
        label(x+24,y+118,"6 mm face    /    3 mm sheets    /    197 mm span",22,"white",True)
    img.save(folder/"contact-sheet.jpg",quality=95,subsampling=0)
