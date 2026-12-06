"""Cut paper admission stubs and a family of interrupted cancellation dies."""
import math
from _common import element, parser, register, rng, slot, svg, write_svg
from ephemera_design import edge_rows, hole_centres, ticket


def generate(root):
    records = []
    for i in range(6):
        seed = 1881+i
        rand = rng(seed)
        drawing = svg("0 0 220 100")
        dropout = rand.uniform(.14,.27)
        for radius in (46,34):
            period = rand.uniform(12,26)
            element(drawing,"circle",cx=50,cy=50,r=radius,stroke_width=2.2 if radius==46 else 1.45,
                    stroke_dasharray=f"{period*(1-dropout):.2f} {period*dropout:.2f}",
                    stroke_dashoffset=rand.uniform(0,12))
        phase = rand.uniform(0,math.tau)
        waves = (5,3,6,4,5,4)[i]
        amplitude = (3,5.6,3,3,3,3)[i]
        period = rand.uniform(22,34)
        for j in range(waves):
            points=[f"{x:.2f} {50+(j-(waves-1)/2)*9+amplitude*math.sin((x-96)*math.tau/21+phase):.2f}" for x in range(96,217,2)]
            element(drawing,"path",d="M"+"L".join(points),stroke_width=1.6,
                    stroke_dasharray=f"{period*(1-dropout):.2f} {period*dropout:.2f}",stroke_dashoffset=rand.uniform(0,period))
        for side,curve in (("top","M12 50a38 38 0 0 1 76 0"),("bottom","M12 50a38 38 0 0 0 76 0")):
            element(drawing,"path",id=f"pm{i+1}-{side}",data_slot="place-"+side,d=curve,stroke="none")
        slot(drawing,"date",24,42,52,16)
        records.append(write_svg(root,__file__,"postmarks","postmark",i+1,seed,drawing,dict(phase=phase,dropout=dropout,waves=waves)))
    for i in range(4):
        seed = 1891+i
        spec=ticket(seed)
        w,h,tear=spec["width"],spec["height"],spec["tear"]
        drawing=svg(f"0 0 {w} {h}")
        rows=edge_rows(spec,steps=5)
        outline=[(x,y) for y,_,x in rows]+[(x,y) for y,x,_ in reversed(rows)]
        edge="M"+"L".join(f"{x:.2f} {y:.2f}" for x,y in outline)+"Z"
        element(drawing,"path",d=edge,stroke_width=.42,data_cut="edge")
        for y in hole_centres(spec):
            element(drawing,"circle",cx=tear,cy=y,r=spec["radius"],stroke_width=.32,data_cut="hole")
        element(drawing,"rect",x=4,y=3,width=w-8,height=h-6,rx=1.25,stroke_width=.52)
        element(drawing,"path",d=f"M8 10H{tear-5:.2f} M8 {h-10:.2f}H{tear-5:.2f}",stroke_width=.40)
        slot(drawing,"title",8,13,tear-13,h-26)
        slot(drawing,"no",tear+4,7,w-tear-9,9)
        slot(drawing,"date",tear+4,h-16,w-tear-9,9)
        records.append(write_svg(root,__file__,"stubs","stub",i+1,seed,drawing,spec))
    register(root,records)


if __name__=="__main__":
    generate(parser().parse_args().root)
