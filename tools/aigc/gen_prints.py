"""Print a four-motif edition from registration layers and cut silhouettes."""
import math
import numpy as np
from PIL import Image, ImageDraw
from _common import ACCENT, EVIDENCE, INK, PAPER, PUBLIC, parser, record, register, rng, save, webp

STYLES = ("linocut", "screenprint", "constructivist")
MOTIFS = ("window", "shelf", "leaf", "stars")


def editions():
    for s, style in enumerate(STYLES):
        for m, motif in enumerate(MOTIFS):
            for i in range(3):
                seed = 1801 + 12*s + 3*m + i
                yield f"aigc-print-{style}-{motif}-{seed}", style, motif, seed, i


class Plate:
    def __init__(self, paper):
        self.image = Image.new("RGB", (1600, 2000), paper)
        self.pen = ImageDraw.Draw(self.image)

    def polygon(self, points, color):
        self.pen.polygon([(round(4*x), round(4*y)) for x, y in points], fill=color)

    def line(self, points, color, w=1):
        self.pen.line([(round(4*x), round(4*y)) for x, y in points], fill=color, width=max(1, round(4*w)))

    def rect(self, x, y, u, v, color):
        self.polygon([(x,y), (u,y), (u,v), (x,v)], color)

    def disc(self, x, y, radius, color):
        self.pen.ellipse(tuple(round(v*4) for v in (x-radius,y-radius,x+radius,y+radius)), fill=color)


def leaf_shape(x, y, length, width, tilt):
    def point(t, side):
        bulge = side * width * math.sin(math.pi*t)**0.85
        return (x + length*t*math.cos(tilt) - bulge*math.sin(tilt),
                y + length*t*math.sin(tilt) + bulge*math.cos(tilt))
    return [point(t/24, side) for side, seq in ((1,range(25)),(-1,range(24,-1,-1))) for t in seq]


def draw(style, motif, seed):
    random = rng(seed)
    paper = PAPER[int(random.integers(2))]
    ink = INK[int(random.integers(2))]
    a,b = {"window":(ACCENT[1],ACCENT[3]), "shelf":(ACCENT[0],ACCENT[1]),
           "leaf":(ACCENT[2],ACCENT[3]), "stars":(ACCENT[3],ACCENT[0])}[motif]
    p = Plate(paper)
    # A six-column index grid governs trim, image edge and registration marks.
    x = 32 + 3*int(random.integers(4))
    y = 41 + 5*int(random.integers(4))
    lin = style == "linocut"
    swiss = style == "constructivist"
    ground = ink if lin else (paper if swiss else b)
    if not swiss:
        edge = [(x+i*4, y+random.uniform(-.375,.375)) for i in range(76)]
        p.polygon(edge + [(x+300,y+(378 if lin and motif=="window" else 353)),(x,y+(378 if lin and motif=="window" else 353))], ground)
    else:
        for j in range(7):
            p.line([(32+56*j,y),(32+56*j,y+355)], ink,.4)
        p.disc(251,171,87,a)
        p.rect(32,319,312,343,b)
    light = paper if not swiss else ink
    shift = int(random.integers(-8, 9))
    if motif == "window":
        # The reveals and cast light share a vanishing direction.
        p.polygon([(x+32,y+78),(x+209,y+34),(x+209,y+228),(x+32,y+256)],light)
        for t in (0.34,0.72):
            u = x+32+177*t
            p.line([(u,y+78-44*t),(u,y+256-28*t)],ground if not swiss else paper,4)
        p.line([(x+32,y+157),(x+209,y+121)],ground if not swiss else paper,4)
        p.polygon([(x+86,y+257),(x+196,y+236),(x+281,y+295),(x+165,y+326)],a)
        if lin:
            for j in range(8):
                p.line([(x+120+j*8,y+62-j*2),(x+125+j*8,y+85-j*2)],ink,1.5)
        for i in range(12):
            p.line([(x+31+i*6,y+272),(x+73+i*6,y+300)],light,.85)
    elif motif == "shelf":
        for row in range(2):
            base = y+149+row*130
            pos = x+17
            for j in range(8-row):
                w = int(random.integers(9,25))
                h = int(random.integers(44,92))
                lean = shift if j in (2,5) else 0
                color = (light,a,b if lin or swiss else ink)[j%3]
                p.polygon([(pos,base),(pos+w,base),(pos+w+lean,base-h),(pos+lean,base-h)],color)
                p.line([(pos+lean+2,base-h+9),(pos+w+lean-2,base-h+9)],ground if not swiss else paper,1.6)
                pos += w+5
            p.line([(x+12,base+4),(x+282,base+4)],light,2)
        p.rect(x+241,y+75,x+245,y+276,a)
    elif motif == "leaf":
        for i in range(4):
            p.line([(x+21+i*62,y+9),(x+3+i*62,y+334)],light,.8)
        p.line([(x+14,y+134),(x+278,y+95)],light,1)
        for j in range(7):
            cx,cy = x+78+17*j,y+311-37*j
            side = 1 if j%2 else -1
            angle = (-.62 if side==1 else -2.35) + random.uniform(-.13,.13)
            length = 72 + int(random.integers(18))
            p.polygon(leaf_shape(cx,cy,length,15+j%3*3,angle),a if j%3 else light)
            p.line([(cx,cy),(cx+.85*length*math.cos(angle),cy+.85*length*math.sin(angle))],ground if not swiss else paper,1.2)
        p.line([(x+61,y+343),(x+185,y+74)],light,2)
    else:
        cx,cy=x+147,y+167
        for rad,start,end in ((115,196,346),(82,2,165),(128,33,135)):
            pts=[(cx+rad*math.cos(math.radians(t)),cy+rad*math.sin(math.radians(t))) for t in range(start,end+1,2)]
            p.line(pts,light,1)
        points=[(x+u+random.uniform(-7,7),y+v+random.uniform(-7,7)) for u,v in
                ((33,184),(78,123),(116,145),(161,81),(208,113),(256,68),(236,200),(281,244))]
        p.line(points,a,1.6)
        for u,v in points:
            p.disc(u,v,4,light)
        p.rect(x+48,y+283,x+149,y+285,a)
    if lin:
        # Gouge marks below the motif echo its direction without stippling the paper.
        for j in range(33):
            u=x+6+j*8
            p.line([(u,y+343),(u+random.uniform(3,9),y+random.uniform(330,338))],paper,random.uniform(.75,2.25))
    elif not swiss:
        # One offset accent plate uses a diagonal 10-master-pixel halftone grid.
        dx = int(random.integers(2,5))/4
        for j in range(8):
            for i in range(33):
                p.disc(x+177+i*2.5+(j%2)*1.25+dx,y+319+j*2.5+dx,.70,a)
        p.line([(x+170+dx,y+341),(x+269+dx,y+341)],a,1)
    if style == "screenprint":
        # Separate and register the warm ink. Its shadow retains the underprinted plate.
        from PIL import ImageColor
        rgb = np.array(p.image)
        mask = (rgb == ImageColor.getrgb(a)).all(axis=2)
        rgb[mask] = ImageColor.getrgb(b)
        displacement = int(random.integers(2,5))
        shifted = np.roll(mask, (displacement,-displacement), axis=(0,1))
        yy,xx = np.ogrid[:rgb.shape[0],:rgb.shape[1]]
        halftone = ((xx+yy)%14-7)**2 + ((xx-yy)%14-7)**2 < 10
        knockout = halftone & (((yy+xx//3)%520)<110)
        rgb[shifted & ~knockout] = ImageColor.getrgb(a)
        p.image = Image.fromarray(rgb)
        p.pen = ImageDraw.Draw(p.image)
    p.line([(32,440),(368,440)],ink,.7)
    for j in range(3):
        p.rect(32+9*j,449,37+9*j,454,(ink,a,b)[j])
    return p.image


def generate(root, picks=None):
    catalog = list(editions())
    chosen = set(picks) if picks else {k for k,s,m,n,i in catalog if s!=STYLES[2] and i==0}
    if len(chosen)!=8 or chosen - {row[0] for row in catalog}:
        raise ValueError("Select eight distinct candidate IDs from the catalog")
    records = []
    for key,style,motif,seed,_ in catalog:
        image = draw(style,motif,seed)
        big,q = webp(image,(960,1200),82,70,80000)
        path = EVIDENCE / "candidates" / (key+".webp")
        save(root/path,big)
        files = [path]
        params = dict(style=style,motif=motif,quality960=q,selected=key in chosen)
        if key in chosen:
            small,params["quality480"] = webp(image,(480,600),82,70,28000)
            for width,data in ((960,big),(480,small)):
                dest = PUBLIC/"prints"/f"{key}-{width}.webp"
                save(root/dest,data)
                files.append(dest)
        records.append(record(root,__file__,key,seed,params,files))
    # Retire only previously registered print variants deselected by --pick.
    from _common import MANIFEST
    import json
    manifest = root/MANIFEST
    current = {p["path"] for r in records for p in r["outputs"]}
    if manifest.exists():
        for row in json.loads(manifest.read_bytes()):
            for out in row["outputs"]:
                old = PUBLIC/"prints"/out["path"].split("/")[-1]
                if row["script"].endswith("/gen_prints.py") and old.as_posix()==out["path"] and out["path"] not in current:
                    (root/old).unlink(missing_ok=True)
    register(root,records)


if __name__ == "__main__":
    cli = parser()
    cli.add_argument("--pick", nargs=8)
    args = cli.parse_args()
    generate(args.root,args.pick)
