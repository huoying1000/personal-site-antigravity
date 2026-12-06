"""Cut paper admission stubs and a family of interrupted cancellation dies."""
import math
from _common import element, parser, register, rng, slot, svg, write_svg


def generate(root):
    records = []
    for i in range(6):
        seed = 1881+i
        rand = rng(seed)
        drawing = svg("0 0 220 100")
        dropout = rand.uniform(.10,.30)
        for radius in (46,34):
            period = rand.uniform(12,26)
            element(drawing,"circle",cx=50,cy=50,r=radius,stroke_width=1.1 if radius==46 else .7,
                    stroke_dasharray=f"{period*(1-dropout):.2f} {period*dropout:.2f}",
                    stroke_dashoffset=rand.uniform(0,12))
        phase = rand.uniform(0,math.tau)
        for j in range(5):
            points=[f"{x:.2f} {30+10*j+3*math.sin((x-96)*math.tau/18+phase):.2f}" for x in range(96,217,2)]
            element(drawing,"path",d="M"+"L".join(points),stroke_width=.85,stroke_dasharray=f"{23*(1-dropout):.2f} {23*dropout:.2f}")
        for side,curve in (("top","M12 50a38 38 0 0 1 76 0"),("bottom","M12 50a38 38 0 0 0 76 0")):
            element(drawing,"path",id=f"pm{i+1}-{side}",data_slot="place-"+side,d=curve,stroke="none")
        slot(drawing,"date",24,42,52,16)
        records.append(write_svg(root,__file__,"postmarks","postmark",i+1,seed,drawing,dict(phase=phase,dropout=dropout)))
    for i in range(4):
        seed = 1891+i
        rand = rng(seed)
        tear = int(rand.integers(135,150))
        drawing = svg("0 0 200 90")
        edge="M2 8L8 2H191L198 9V12"+"a1.20 1.20 0 0 0 0 2.40v1.60"*16+"V82L192 88H8L2 82Z"
        element(drawing,"path",d=edge,stroke_width=1.2)
        element(drawing,"path",d=f"M{tear} 3v84",stroke_dasharray="2 2",stroke_width=.75)
        element(drawing,"path",d=f"M12 14H{tear-9} M12 70H{tear-9}",stroke_width=.55)
        slot(drawing,"title",14,23,tear-27,35)
        slot(drawing,"no",tear+3,13,186-tear,18)
        slot(drawing,"date",tear+3,52,186-tear,15)
        records.append(write_svg(root,__file__,"stubs","stub",i+1,seed,drawing,dict(tearX=tear)))
    register(root,records)


if __name__=="__main__":
    generate(parser().parse_args().root)
