"""Twelve small engraved bookplates with a reserved owner cartouche."""
import math
from _common import element, parser, register, rng, slot, svg, write_svg

EMBLEMS = (
    "M34 53l30 -8v27l-30 8z M48 49v27 M34 65l30 -8",
    "M50 56q-9 -8 -21 -7v25q14 0 21 7q9 -7 21 -7V49q-12 -1 -21 7v25 M33 55l12 4 M55 60l12 -4",
    "M36 77q-7 -26 28 -32q4 27 -28 32z M34 80l26 -30 M45 66l-1 -9 M51 60l8 -1",
    "M50 43l3 14l12 5l-12 4l-3 15l-4 -15l-12 -4l12 -5z M30 47l3 3 M68 78l3 3")


def generate(root):
    records = []
    for i in range(12):
        seed = 1861+i
        rand = rng(seed)
        drawing = svg("0 0 100 130")
        if i%2:
            for x,top in ((5,4),(8,8)):
                element(drawing,"path",d=f"M{x} 124V32Q50 {top-23} {100-x} 32v92Z",stroke_width=.8)
        else:
            for x in (5,8):
                element(drawing,"rect",x=x,y=x,width=100-2*x,height=130-2*x,stroke_width=.85 if x==5 else .4)
        petals = int(rand.integers(7,15))
        for j in range(2):
            points = []
            for t in range(145):
                a=t*math.tau/144
                radius=29+2.5*math.cos(petals*a+j*math.pi)
                points.append(f"{50+radius*math.cos(a):.2f} {62+radius*math.sin(a):.2f}")
            element(drawing,"path",d="M"+"L".join(points)+"Z",stroke_width=.4)
        element(drawing,"path",d=EMBLEMS[i%4],stroke_width=1.1)
        element(drawing,"path",d="M19 97h62 M32 118h36",stroke_width=.55)
        slot(drawing,"owner",18,100,64,15)
        records.append(write_svg(root,__file__,"exlibris","exlibris",i+1,seed,drawing,
                                 dict(emblem=("window","book","leaf","star")[i%4],petals=petals)))
    register(root,records)


if __name__=="__main__":
    generate(parser().parse_args().root)
