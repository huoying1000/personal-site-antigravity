"""Twelve small engraved bookplates with a reserved owner cartouche."""
import math
from _common import element, parser, register, rng, slot, svg, write_svg

EMBLEMS = (
    "M34 53l30 -8v27l-30 8z M48 49v27 M34 65l30 -8",
    "M50 56q-9 -8 -21 -7v25q14 0 21 7q9 -7 21 -7V49q-12 -1 -21 7v25 M33 55l12 4 M55 60l12 -4",
    "M36 77q-7 -26 28 -32q4 27 -28 32z M34 80l26 -30 M45 66l-1 -9 M51 60l8 -1",
    "M50 43l3 14l12 5l-12 4l-3 15l-4 -15l-12 -4l12 -5z M30 47l3 3 M68 78l3 3",
    "M31 65q5-11 19-10q16 1 20 10l-3 9H34z M39 65q11-8 23 0 M63 57l5-8 M35 74l-2 5h34l-2-5",
    "M40 67l5-21h10l5 21z M38 70h24 M50 70v9 M41 79h18 M45 44q5-5 10 0",
    "M30 53a9 9 0 1 0 18 0a9 9 0 1 0-18 0z M45 60l20 19 M56 71l4-5 M61 75l4-4",
    "M29 50h42v28H29z M29 50l21 16l21-16 M29 78l14-14 M71 78L57 64",
)
EMBLEM_NAMES = ("window","book","leaf","star","inkstone","lamp","key","envelope")


def generate(root):
    records = []
    for i in range(12):
        seed = 1861+i
        rand = rng(seed)
        drawing = svg("0 0 100 130")
        if i%2:
            for x,top in ((5,4),(8,8)):
                element(drawing,"path",d=f"M{x} 124V32Q50 {top-23} {100-x} 32v92Z",stroke_width=1.95 if x==5 else .72)
        else:
            for x in (5,8):
                element(drawing,"rect",x=x,y=x,width=100-2*x,height=130-2*x,stroke_width=1.8 if x==5 else .70)
        petals = int(rand.integers(7,15))
        for j in range(2):
            points = []
            for t in range(145):
                a=t*math.tau/144
                radius=29+2.5*math.cos(petals*a+j*math.pi)
                points.append(f"{50+radius*math.cos(a):.2f} {62+radius*math.sin(a):.2f}")
            element(drawing,"path",d="M"+"L".join(points)+"Z",stroke_width=.64)
        element(drawing,"path",d=EMBLEMS[i%len(EMBLEMS)],stroke_width=1.2)
        element(drawing,"path",d="M19 97h62 M32 118h36",stroke_width=.64)
        slot(drawing,"owner",18,100,64,15)
        records.append(write_svg(root,__file__,"exlibris","exlibris",i+1,seed,drawing,
                                 dict(emblem=EMBLEM_NAMES[i%len(EMBLEMS)],petals=petals)))
    register(root,records)


if __name__=="__main__":
    generate(parser().parse_args().root)
