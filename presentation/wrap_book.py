"""Printable drawings, illustrated workshop booklet and an asset contact sheet."""
from pathlib import Path
import csv,math
import fitz
from pypdf import PdfReader
from PIL import Image,ImageDraw,ImageFont,ImageOps
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4

INK="#142F39"
TEAL="#007E80"
GOLD="#FEC601"
PALE="#EBF4F1"
MUTED="#46636B"
W,H=A4
FONTS=Path("C:/Windows/Fonts")
for name,path in (("UI","arial.ttf"),("Bold","arialbd.ttf"),("Mono","consola.ttf")):
    pdfmetrics.registerFont(TTFont(name,str(FONTS/path)))

class Book:
    def __init__(self,d,p):
        self.dir=d
        self.p=p
        self.s=p["settings"]
        self.c=canvas.Canvas(str(d/"assembly.pdf"),pagesize=A4)
        self.c.setTitle(self.s["name"]+" / Double-sided drawer unit")
        self.c.setAuthor("OOBB · V210")
        self.no=0
        self.pages=[]
        self.notes=[]
    def box(self,x,y,w,h,col):
        self.c.setFillColor(HexColor(col))
        self.c.rect(x,H-y-h,w,h,stroke=0,fill=1)
    def txt(self,x,y,text,size=11,col=INK,font="UI",limit=None):
        if limit:
            size=min(size,limit*size/max(1,pdfmetrics.stringWidth(str(text),font,size)))
        self.c.setFillColor(HexColor(col)); self.c.setFont(font,size)
        self.c.drawString(x,H-y,str(text))
    def page(self,label,title,desc):
        if self.no:
            self.c.showPage()
        self.no+=1
        self.pages.append(title)
        self.notes.extend([("# " if self.no==1 else "## ")+title,"",desc,""])
        self.c.bookmarkPage("p"+str(self.no))
        self.c.addOutlineEntry(title,"p"+str(self.no))
        self.box(0,0,W,6,TEAL)
        self.txt(38,40,"OOBB   /   V210      +      "+label.upper(),10,TEAL,"Bold")
        self.txt(490,40,f'SYS {self.s["bin"]}',11,INK,"Mono")
        self.txt(37,88,title,30,INK,"Bold",520)
        self.txt(39,114,desc,11,MUTED,"UI",519)
        self.box(38,795,519,1,"#BCD0CE")
        self.txt(38,817,self.s["name"].upper()+"    /    ALL DIMENSIONS IN MM",9,MUTED,"Mono",415)
        self.txt(522,817,f"{self.no:02d}",11,TEAL,"Bold")
    def photo(self,name,y=137,h=363):
        self.notes.extend([f"![{self.pages[-1]}]({name}.jpg)",""])
        im=Image.open(self.dir/(name+".jpg"))
        w=519
        # Crop the neutral sweep, preserving the complete assembly.
        scale=min(w/im.width,h/im.height)
        self.box(38,y,w,h,PALE)
        self.c.drawImage(str(self.dir/(name+".jpg")),38+(w-im.width*scale)/2,H-y-h,
                         im.width*scale,h,preserveAspectRatio=True)
    def steps(self,steps,y=518,dy=85):
        for i,(title,text) in enumerate(steps):
            self.notes.extend([f"{i+1}. **{title}**  {text}",""])
            self.box(38,y,28,23,GOLD)
            self.txt(45,y+16,f"{i+1:02d}",11,INK,"Bold")
            self.txt(78,y+14,title,13,INK,"Bold")
            words=text.split()
            lines=[]
            line=""
            for word in words:
                candidate=(line+" "+word).strip()
                if pdfmetrics.stringWidth(candidate,"UI",10.6)>474:
                    lines.append(line);line=word
                else:
                    line=candidate
            lines.append(line)
            if len(lines)>3 or y+32+14*(len(lines)-1)>789:
                raise ValueError("Book text overflows: "+text)
            for j,l in enumerate(lines):
                self.txt(78,y+32+j*14,l,10.6,MUTED)
            y+=dy
    def table(self,rows,xs,y,dy=26):
        for i,row in enumerate(rows):
            self.notes.append("| "+" | ".join(map(str,row))+" |")
            if i==0:
                self.notes.append("|"+" --- |"*len(row))
            self.box(38,y,519,dy,INK if i==0 else (PALE if i%2 else "#F8FAFA"))
            for k,(x,val) in enumerate(zip(xs,row)):
                width=(xs[k+1] if k+1<len(xs) else 557)-x-8
                self.txt(x,y+dy*.65,val,10,"#ffffff" if not i else INK,
                         "Bold" if not i or not k else "Mono",width)
            y+=dy
        self.notes.append("")
    def draw_boards(self):
        self.notes.extend(["[Full size cutting diagram](cuts.svg) · [Drill coordinates](drilling.csv) · [Cut list](cuts.csv)",""])
        p=self.p
        for i,b in enumerate(p["boards"]):
            y=150+i*154
            length=b["length"]
            scale=490/length
            self.txt(39,y,b["side"].upper()+f'    /    {length:g} × {b["depth"]:g} × {b["thickness"]:g}',12,INK,"Bold")
            self.txt(363,y,"FRONT EDGE AT TOP",9,TEAL,"Mono")
            self.box(48,y+18,490,71,"#EBD6B9")
            self.box(48,y+18,490,2,INK)
            for key,color,r in (("cross",TEAL,3.5),("pilots","#BD431A",2.5)):
                for u in b[key]:
                    x=48+scale*u
                    for v in (28,79):
                        self.c.setFillColor(HexColor(color));self.c.circle(x,H-y-v,r,fill=1,stroke=0)
            self.txt(58,y+57,"0   >   measure from "+("left" if b["side"] in ("top","bottom") else "top")+" in the front view",9,INK,"Mono")
            self.txt(48,y+106,"M6    "+'    '.join(f"{x:g}" for x in b["cross"]),10,TEAL,"Bold")
            self.txt(48,y+123,"PILOT    "+'    '.join(f"{x:g}" for x in b["pilots"]),10,"#A13E19","Bold",503)
        self.txt(38,778,"Locations along each cut board. The depth is compressed here. Use drilling.csv for coordinates.",10,MUTED)
    def grid(self):
        self.notes.extend(["![Beam layout](assembly.svg)",""])
        p=self.p
        scale=min(470/p["width"],380/p["height"])
        left=(W-scale*p["width"])/2
        top=136
        def rect(x,y,w,h,col):
            self.box(left+x*scale,top+y*scale,w*scale,h*scale,col)
        rect(0,0,p["width"],p["height"],"#D4A366")
        rect(12,12,p["width"]-24,p["height"]-24,PALE)
        for i in range(p["grid"][0]):
            for j in range(p["grid"][1]):
                dx,dy=p["repeat"]
                x=p["origin"][0]+i*dx;y=p["origin"][1]+j*dy
                rect(x,y,dx,dy,TEAL if i%2==0 else "#344953")
                units=2 if p["settings"]["bin"]=="209" else 1
                for u in range(units):
                    rect(x+8,y+u*dy/units+5,dx-16,dy/units-10,"#ffffff")
        for rail in p["rails"]:
            x,y,side=rail["x"],rail["y"],rail["side"]
            if side:
                if side in ("left","right"):
                    rect(0 if side=="left" else x,y-5,x if side=="left" else p["width"]-x,10,GOLD)
                else:
                    rect(x-5,0 if side=="top" else y,10,y if side=="top" else p["height"]-y,GOLD)
            rect(x-6,y-6,12,12,GOLD if side else "#677980")
    def save(self):
        self.c.save()
        pdf=self.dir/"assembly.pdf"
        reader=PdfReader(str(pdf))
        if any(not page.extract_text() for page in reader.pages):
            raise ValueError("Blank booklet page")
        with fitz.open(pdf) as f:
            for name,ids in [("cut-sheet",[3,4,5]),("cut-list",[3]),("print-list",[1,2])]:
                target=fitz.open()
                for i in ids:target.insert_pdf(f,from_page=i,to_page=i)
                target.save(self.dir/(name+".pdf"),garbage=4,deflate=True)
            rowcount=math.ceil(len(f)/4)
            sheet=Image.new("RGB",(1660,116+rowcount*576),"#E2EBE9")
            draw=ImageDraw.Draw(sheet)
            draw.rectangle((0,0,1660,90),fill=INK)
            draw.text((28,22),self.s["name"]+"    /    SYSTEMPAK "+self.s["bin"],font=ImageFont.truetype(str(FONTS/"arialbd.ttf"),28),fill="white")
            draw.text((1295,32),"V210    /    BOOKLET",font=ImageFont.truetype(str(FONTS/"consola.ttf"),24),fill="#85E3DD")
            for i,page in enumerate(f):
                pix=page.get_pixmap(matrix=fitz.Matrix(.64,.64),alpha=False)
                im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
                x=24+(i%4)*410;y=113+(i//4)*576
                sheet.paste(im,(x,y))
                draw.text((x,y+546),f"{i+1:02d}   "+self.pages[i][:34],font=ImageFont.truetype(str(FONTS/"arialbd.ttf"),17),fill=INK)
            sheet.save(self.dir/"booklet-pages.jpg",quality=94)
            from presentation.wrap_contact import contact
            contact(self.dir,self.p,f)
        return self.pages


def publish(folder,record,jobs,report):
    p=record["plan"]
    s=p["settings"]
    bom=p["bom"]
    n=p["count"]
    a=len(p["anchors"])
    col=s["columns"]
    row=s["rows"]
    sku=s["bin"]
    b=Book(folder,p)
    b.page("Build guide",s["name"],f"Systempak {sku}   /   {col} × {row} drawers per face   /   Double-sided   /   {n} open pots")
    b.photo("studio",137,433)
    for i,(value,label) in enumerate(((f'{p["width"]:g} × {p["height"]:g}',"PLYWOOD  /  W × H"),("209 mm","BOARD DEPTH"),(f'{p["capacity_ml"]/1000:g} L',"NOMINAL VOLUME"))):
        x=38+i*176
        b.box(x,592,166,73,PALE)
        b.txt(x+11,624,value,18,INK,"Bold",146)
        b.txt(x+11,648,label,9,TEAL,"Bold")
    b.txt(38,691,"02–03   Hardware and prints     /     04–06   Cut list and cut sheet     /     07–12   Assembly",11,TEAL,"Bold",519)
    b.steps([("Start with a dry fit","Print two panels, an edge strip, one of each beam, two plugs and a mounting pair. Check a real open pot and a 12 mm plywood offcut before printing the full kit.")],712)
    b.page("01    /    Materials","Gather the hardware","Counts cover both banks. All printed parts are listed on the next page.")
    b.table([("Purchase","Specification","Qty"),("Open pots",f"Systempak {sku}, no lids",n),("Plywood","12 mm, four boards",4),
             ("Machine screw","M3 × 25 countersunk",2*a),("Hex nut","M3 plain",2*a),("Wing screw","4 × 12 pan head wood",2*a),
             ("Corner screw","M6 × 25 pan head",16),("Cross dowel","M6, Ø10 × 12, centred bore",16)],(48,224,489),143,32)
    b.steps([("Tools","Prepare a square, calipers, clamps, a depth stop, a saw, a drill guide and bits for the cross dowels, edge holes and pilots. Check the screw lengths against the actual stock."),
             ("Face geometry","The staggered sheets are 3 mm thick. Two layers meet at each 5.6 mm CAD square. Use the 197 mm span beams and 6 mm face plugs. The opening gap is 3 mm."),
             ("Dry assembly","Use a level bench and a second pair of hands for the rear face. Keep pot travel clear on both sides. The rendered pots are estimates. The assembly has no tested load rating."),
             ("Before loading","Secure the unit against tipping using fixings appropriate to its final support. Keep the lower drawers for heavier contents. Verify the wrap, anchors and clearances under a light trial load.")],430,89)
    b.page("02    /    Production","Print the kit","Open the projects in print/ as Bambu Studio projects. The runs column tells you how many times to print each plate.")
    table=[("Plate file","Slot","Parts","Runs","Total")]
    for j in jobs:table.append((j["file"],j["slot"],j["per_plate"],j["runs"],j["quantity"]))
    b.table(table,[47,303,373,437,493],135,min(26,430/len(table)))
    b.steps([("Layered sheets","Map filament 2 to teal PLA and 4 to black PETG. Each stack starts in PLA and changes material every 3 mm. Leave the sheets touching and inspect the slicer preview before sending."),
             ("Separate and sort","Split cooled stacks and clear the holes. Five sheets give three teal and two black. Colours in the views illustrate positions. Fit either colour at any depth. Use black slot 1 for beams and plugs, yellow slot 3 for brackets.")],596,96)
    b.page("03    /    Timber","Plywood cut list","Four boards in millimetres. Use finished sizes and allow for the saw kerf between boards.")
    b.table([("Board","Length","Depth","Stock","Qty")]+[(u["side"].title(),f'{u["length"]:g}',f'{u["depth"]:g}',f'{u["thickness"]:g}',1) for u in p["boards"]],[48,201,304,410,498],140,29)
    b.box(38,310,519,274,PALE)
    k=min(210/p["width"],194/p["height"])
    w=p["width"]*k; h=p["height"]*k
    x=167-w/2;y=430-h/2;t=min(7,w/4,h/4)
    for i,(off,v,dx,dy) in enumerate(((0,0,w,t),(w-t,t,t,h-2*t),(0,h-t,w,t),(0,t,t,h-2*t))):
        b.box(x+off,y+v,dx,dy,["#BE8C56",TEAL,"#BE8C56",TEAL][i])
    b.txt(65,555,f'Outside   {p["width"]:g} × {p["height"]:g} mm',12,INK,"Bold",210)
    b.box(295,330,1,231,"#BAD3D0")
    b.txt(315,352,"TOP ROW ONLY",11,TEAL,"Bold")
    b.txt(315,375,f'{p["trim"]["panels"]} panels across both faces',11,INK,"Bold")
    b.box(319,447,212,12,TEAL)
    for cx in (327,523):
        b.box(cx-8,458,16,42,TEAL)
        b.box(cx-4,479,8,8,PALE)
        path=b.c.beginPath()
        path.moveTo(cx-6,H-447)
        for px,py in ((-6,433),(-11,411),(11,411),(6,433),(6,447)):
            path.lineTo(cx+px,H-py)
        path.close()
        b.c.setFillColor(HexColor("#E1A272"))
        b.c.drawPath(path,fill=1,stroke=0)
    b.txt(365,435,"Cut flush here",10,"#A13E19","Bold")
    for pos in range(308,542,9):
        b.box(pos,446,6,1.6,"#A13E19")
    b.txt(315,527,"Remove both projecting tabs.",11,INK,"Bold")
    b.txt(315,548,"Keep the rail and square holes intact.",10,MUTED)
    b.steps([("Fit the sides between the boards","The top and bottom span the full outside width. Stand the two equal uprights between them. Mark each front edge and the board names before drilling."),
             ("Keep the finished size","Use cuts.csv for finished sizes. Add your saw kerf between pieces. In cuts.dxf use OUTLINE for the perimeter. The other layers are hole locations and notes. Check scale against a 209 mm edge.")],610,87)
    b.page("04    /    Drilling","Cut sheet and drilling map","All positions are local to each cut board. Mark from the same datum on both edges.")
    b.draw_boards()
    b.page("05    /    Joinery","Bore the corner joints","Use the bracket and a scrap joint to verify hole centres and fastener fit first.")
    b.box(38,138,519,265,PALE)
    b.box(112,220,391,78,"#D7AB75")
    b.box(94,210,18,98,GOLD)
    b.box(112,206,102,12,GOLD);b.box(112,300,102,12,GOLD)
    b.box(195,218,58,82,"#74888D")
    b.box(78,249,174,20,INK);b.box(70,235,18,48,INK)
    b.txt(56,181,"M6 × 25",13,INK,"Bold")
    b.txt(202,181,"Ø10 × 12 cross dowel",12,INK,"Bold")
    b.txt(309,249,"12 mm plywood",13,INK,"Bold")
    b.txt(309,270,"Bore on the 6 mm midline",10,INK)
    b.txt(112,346,"16 mm to barrel centre from the plywood edge",12,INK,"Bold")
    b.txt(112,375,"Section through one corner leg   /   diagram only",9,TEAL,"Mono")
    b.steps([("Cross drill","At each teal mark drill Ø10 through the broad face, centred 16 mm from the front or rear edge. Clamp a backing block. Check the actual dowel diameter and thread position."),
             ("Drill the mating edge","At the same length coordinate drill Ø6.6 into the edge, centred in the 12 mm stock and 23 mm deep. Keep it square. Orient the barrel thread toward the edge bore."),
             ("Fit the corners loosely","Fit four corner_l parts at the front and four corner_l_mirror at the rear. Use two M6 screws per bracket. Trial fit, then open the wrap to install the face assembly."),
             ("Reserve the orange marks","These locate the return wings 14 mm from each edge. Transfer the holes from the fitted mounts before drilling. Test pilot diameter on scrap and stop at 8 mm depth.")],432,88)
    b.page("06    /    Face layout","Stack the columns","Front through-view. Yellow marks the screw beams. All other squares take snap beams.")
    b.grid()
    b.steps([("Trim only the top row",f'On each face trim both tabs flush on {col} top panels (about {p["trim"]["projection"]:g} mm, page 4). Keep every lower tab. With the wide lips up, slot the lower panels into the sockets above.'),
             ("Offset alternate columns","Start at the left in the through-view. Put the first column in the front plane, the next one 3 mm behind. Repeat across. Align each pair of squares. Repeat the same through-view at the back."),
             ("Fill the two outside edges","Fit the missing sheet at each outer column. From top to bottom fit strips of "+", ".join(map(str,p["edges"]))+" seats on each side. Spine outward. Turn the right strips over. Rotate any ten-seat strip out of its print angle.")],531,84)
    b.page("07    /    Assembly","Connect the banks","The two faces share the same beams. The exploded view shows their assembly direction.")
    b.photo("exploded",134,389)
    b.steps([("Prepare the screw beams",f'Put one M3 nut in each end pocket of all {a} screw beams. Follow the yellow seats on page 7. Keep every runner under the lip and both stops toward the middle.'),
             ("Seat the snap beams",f'At the remaining {bom["snap_beam"]} positions push the clips through both layers. Check that the hooks emerge before pressing the plug into the slot. The broad cap covers the panel joint.'),
             ("Bring up the rear face","Support the frame square and parallel. Align the rear holes from the same through-view. Engage all remaining clips. Press the rear plugs home. Leave the screw positions free for the yellow mounts.")],538,83)
    b.page("08    /    Brackets","Fit the return wings","The wing folds over the outside of the plywood. The square boss points into the paired sheets.")
    b.photo("detail",139,370)
    b.steps([("Choose each arm","Use mount_side on the uprights. Use mount_bottom along the base. At the top use mount_top at the front and mount_top_rear behind. The slender neck sits between the pot rims."),
             ("Fasten the beam end","Insert the square boss. Start an M3 × 25 countersunk screw into the captured nut. Check the head sits flush and the runner stays level. Keep the screw loose while squaring the wrap."),
             ("Fit the timber","Slide each board between the front and rear wings. Align the corners and barrel nuts. Compare diagonals, seat the corner screws, then snug the beam screws. Transfer the orange marks to the broad faces.")],525,85)
    b.page("09    /    Alignment","Square the wrap","Check every wing against the plywood before fixing.")
    b.photo("skeleton",134,411)
    b.steps([("Check the dimensions",f'Outside timber dimensions are {p["width"]:g} × {p["height"]:g} × 209 mm. Both outside diagonals should measure {math.hypot(p["width"],p["height"]):.1f} mm. Recheck after fitting the anchors.'),
             ("Secure the wings",f'At each of the {2*a} wing positions use one 4 × 12 pan head wood screw. Check the pilot depth and make sure no tip protrudes. Tighten by hand. Inspect the top necks for distortion.'),
             ("Check every runner","Confirm all square bosses are seated. Each clip needs one locking plug. If a drawer binds, remove it and inspect the corresponding runner, seat and latch before proceeding.")],559,78)
    b.page("10    /    Commissioning","Test both faces","Insert a single open pot on each bank before filling the remaining positions.")
    b.photo("reverse",137,420)
    b.steps([("Check the rims","Slide one pot in until it reaches the central stop. Verify the lip sits level on the runners, the catches retain it, and its opposite drawer can still close."),
             ("Repeat across the unit",f'Use {n//2} open Systempak {sku} pots per side. Try the outside and top positions first. Never force a pot over a latch. The model assumes lids are removed.'),
             ("Inspect after first use","Check for loose fixings, separated print layers and wing flex. Retighten as needed. Confirm the unit remains secure before increasing the load.")],573,73)
    b.page("11    /    Reference","Files and checks","Keep the cad and print subfolders with the assembly sources.")
    b.table([("File","Use"),("assembly.scad","Inspect the assembly with its installed clips"),
             ("assembly.blend","Edit the linked production meshes and views"),("assembly.json","Positions, counts and part IDs"),
             ("print/jobs.json","Plate repeats and slice results"),("cad/*.stl","Loose models including visual references"),
             ("cuts.dxf + cuts.svg","Board outlines and drill map"),("cuts.csv + drilling.csv","Finished cut sizes and hole coordinates"),
             ("validation.json","Assembly interference checks")],[48,254],149,31)
    b.steps([("Build record",f'{report["installed"]} installed pieces, {report["passages"]} drawer passages and {report["unique_boolean_checks"]} distinct intersection checks. Largest unintended overlap {report["max_intersection_mm3"]:g} mm³.'),
             ("Manufacturing files","Use the 3MF files on page 3. The installed_snap model shows the arms spread by the plug. Print the relaxed snap_beam. The pot is illustrative."),
             ("Sources and limits","AI-assisted OOBB design. Shelf corner models come from the shelf unit v5 library. Pot taper and material behaviour need a real trial. Clearances are CAD checks. No load or durability test has been performed.")],469,98)
    pages=b.save()
    from presentation.wrap_viewer import publish_viewer
    publish_viewer(folder,p)
    (folder/"printing.txt").write_text("\n".join(b.notes).replace("**",""),encoding="utf8")
    (folder/"assembly-instructions.md").write_text("\n".join(b.notes),encoding="utf8")
    return pages


def check_publication(folder,plan):
    """Reject missing assets, stale board data and documents hidden behind the hero."""
    from presentation.catalogue import WORKSHOP_FILES
    for filename in (*WORKSHOP_FILES,"drilling.csv","cuts.svg","cuts.dxf"):
        asset=folder/filename
        if not asset.is_file() or not asset.stat().st_size:
            raise ValueError(f"Missing workshop file {asset}")
    for root,prefix in ((folder,""),(folder.parent.parent,f"parts/{folder.name}/")):
        readme=(root/"README.md").read_text(encoding="utf8").split("![",1)[0]
        for file in WORKSHOP_FILES:
            if f"]({prefix}{file})" not in readme:
                raise ValueError(f"Missing prominent {file} link in {root}/README.md")
    with (folder/"cuts.csv").open(encoding="utf8",newline="") as stream:
        rows=list(csv.DictReader(stream))
    expected=[(b["side"],1,b["length"],b["depth"],b["thickness"],"plywood") for b in plan["boards"]]
    actual=[(r["board"],int(r["qty"]),float(r["length_mm"]),float(r["depth_mm"]),
             float(r["thickness_mm"]),r["material"]) for r in rows]
    if expected!=actual:
        raise ValueError("Cut list differs from the current board plan")
    def pages(file):
        with fitz.open(folder/file) as doc:
            return [" ".join(page.get_text().split()) for page in doc]
    guide=pages("assembly.pdf")
    if len(guide)!=12 or not all(guide) or "Plywood cut list" not in guide[3] or "Cut sheet and drilling map" not in guide[4]:
        raise ValueError("The assembly guide must include the cut list and drilling map")
    for name,text in (("cut-list.pdf",guide[3:4]),("cut-sheet.pdf",guide[3:6]),("print-list.pdf",guide[1:3])):
        if pages(name)!=text:
            raise ValueError(f"{name} differs from the assembly guide")
    for side,qty,length,depth,stock,_ in expected:
        row=f"{side.title()} {length:g} {depth:g} {stock:g} {qty}"
        label=f"{side.upper()} / {length:g} × {depth:g} × {stock:g}"
        if row not in guide[3] or label not in guide[4]:
            raise ValueError(f"Missing or stale PDF dimensions for {side}")
    from presentation.wrap_viewer import check_viewer
    check_viewer(folder)
