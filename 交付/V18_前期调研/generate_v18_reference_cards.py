"""Draw original composition cards with Pillow. Run from any directory on Windows."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
FONT = Path("C:/Windows/Fonts")
INK, RULE, ACCENT = "#342920", "#b49d7d", "#f0b772"
CLOCKS = ["01:30 凌晨", "05:15 黎明", "07:30 清晨", "12:00 正午",
          "15:30 下午", "18:15 黄昏", "21:30 晚上"]
# Each row: space shadow, main light, material, reading paper.
ROOMS = [
    ("01", "采光书房", "窗光沿书脊移动，手记位于近景", "窗景", "手记", "台灯", [
        "24272f 808ca3 573a30 362c28", "3f4b5c b1bcdc 6d5140 38312a",
        "807e72 e4e6dc 82604a ede2cd", "999084 f6eedb 986e4f f5e9d3",
        "938373 ead5b6 8c624a f2e4ca", "54404a d7a178 714938 3b2e28",
        "26272f d09b70 553727 312621",
    ]),
    ("02", "玻璃花房", "玻璃竖框保持纵深，配图在栽培台落脚", "玻璃窗", "栽培台", "植物签", [
        "202a2a 526671 3a4a3b 29342b", "394b4d 90a8b1 53705b 303b30",
        "687f75 d6e3d3 859177 e5e8d7", "7c8b75 e9edcf 9b9273 f2ecd8",
        "687b68 d8d7b1 918167 ece4cc", "514d45 ca9c75 686853 38362a",
        "202a25 c09b70 455645 2b3127",
    ]),
    ("03", "暗木人际档案馆", "星群墙先给全景，实木抽屉承接检索", "星群墙", "索引柜", "档案夹", [
        "221e27 776b81 493233 332624", "333947 9692aa 604739 382c27",
        "70655d cdc8b6 745544 e7d9c5", "807461 e6d8b7 8a6249 f0e2c9",
        "6f6354 d5bb91 765440 ebdcc1", "4f3831 bc8963 664334 3a2a25",
        "281f20 bc8c62 50352a 332520",
    ]),
]


def font(size, bold=False):
    return ImageFont.truetype(str(FONT / ("msyhbd.ttc" if bold else "msyh.ttc")), size)


def viewport(draw, panel, size, room, colors):
    x, y, w, h = panel
    vw, vh = size
    mobile = vw < 500
    sx, sy = w / vw, h / vh
    shadow, light, wood, paper = colors
    def box(a, b, c, d):
        return tuple(round(v) for v in (x + a*sx, y + b*sy, x + c*sx, y + d*sy))
    def rect(bounds, fill=None, outline=None, width=1):
        draw.rectangle(box(*bounds), fill=fill, outline=outline, width=width)
    def line(points, fill, width=1):
        draw.line([(round(x+a*sx), round(y+b*sy)) for a,b in points], fill=fill, width=width)
    def caption(bounds, label, color=INK):
        a,b,c,d=box(*bounds)
        draw.text(((a+c)/2,(b+d)/2),label,font=font(15 if mobile else 17,True),fill=color,anchor="mm")

    ceiling, bar = (56, vh-104) if mobile else (72, vh-72)
    rect((0,0,vw,vh),shadow)
    rect((0,0,vw,ceiling),INK)
    caption((0,0,vw,ceiling),"返回   ·   光照   ·   声音","#f3e7d3")
    mid = vw/2
    # Projected room depth converges on the back wall; the foreground remains clear for touch.
    for end in (0,vw):
        line([(end,ceiling),(mid,ceiling+112),(end,bar)],RULE)
    far = (vw*.15,ceiling+32,vw*.85,ceiling+(223 if mobile else 345))
    rect(far,wood,RULE,2)
    xa,ya,xb,yb = far
    inner = (xa+vw*.05,ya+20,xb-vw*.05,yb-32)
    if room[0] in ("01","02"):
        rect(inner,light,RULE,2)
        ia,ib,ic,id_ = inner
        for q in ((.34,.66) if room[0]=="02" else (.50,)):
            line([(ia+(ic-ia)*q,ib),(ia+(ic-ia)*q,id_)],wood,3)
        line([(ia,(ib+id_)/2),(ic,(ib+id_)/2)],wood,2)
        if room[0]=="02":
            for q in (.17,.44,.78):
                xx=ia+(ic-ia)*q
                for dx,dy in [(-.08,36),(.06,54),(.08,18)]:
                    line([(xx,id_),(xx+vw*dx,id_-dy)],"#596c52",3)
    else:
        ia,ib,ic,id_=inner
        rect(inner,INK,RULE)
        for n in range(37):
            xx=ia+((n*67+17)%97)/100*(ic-ia)
            yy=ib+((n*31+12)%97)/100*(id_-ib)
            r=2.9 if n%7==0 else 1.1
            px,py,_,_=box(xx,yy,xx,yy)
            draw.ellipse((px-r,py-r,px+r,py+r),fill=light if n%5==0 else RULE)

    table_y=424 if mobile else 518
    rect((vw*.08,table_y-25,vw*.92,bar-35),wood,RULE,2)
    if room[0]=="03":
        for i in range(3):
            for q in range(4):
                a=vw*(.13+.19*q)
                b=table_y+i*(36 if mobile else 48)
                c=a+vw*.16
                rect((a,b,c,b+27),wood,light)
        rect((vw*.66,table_y+62,vw*.88,table_y+143),paper,INK,2)
    else:
        if room[0]=="01":
            bottom=table_y+(108 if mobile else 133)
            rect((vw*.16,table_y+10,vw*.58,bottom),paper,INK,2)
            spine=vw*.37
            line([(spine,table_y+11),(spine,bottom)],wood,2)
            for q in (.20,.41):
                for dy in (34,47,60):
                    line([(vw*q,table_y+dy),(vw*(q+.12),table_y+dy)],RULE)
            lamp_x=vw*.77
            line([(lamp_x,table_y+70),(lamp_x,table_y+133)],INK,3)
            rect((lamp_x-vw*.042,table_y+128,lamp_x+vw*.042,table_y+136),INK)
            points=[(lamp_x-vw*.042,table_y+28),(lamp_x+vw*.034,table_y+28),
                    (lamp_x+vw*.065,table_y+74),(lamp_x-vw*.068,table_y+74)]
            draw.polygon([(x+a*sx,y+b*sy) for a,b in points],fill=light,outline=INK,width=2)
        else:
            rect((vw*.16,table_y+5,vw*.82,table_y+(108 if mobile else 133)),paper,INK,2)
            for q in (.23,.40,.58,.75):
                a,b,c,d=box(vw*q-15,table_y+15,vw*q+15,table_y+50)
                draw.ellipse((a,b,c,d),fill="#637961",outline=wood,width=2)
            rect((vw*.72,table_y+69,vw*.81,table_y+100),light,wood)
            line([(vw*.735,table_y+80),(vw*.798,table_y+80)],INK)
    hits = ([(20,112,370,394), (20,430,242,604), (252,478,370,604)] if mobile else
            [(230,155,1210,435), (230,524,884,680), (912,542,1210,680)])
    for bounds,label in zip(hits, room[-4:-1]):
        a,b,c,d=box(*bounds)
        draw.rounded_rectangle((a,b,c,d),radius=5,outline=ACCENT,width=3)
        draw.rectangle((a+4,b+4,a+69,b+29),fill="#352720")
        draw.text((a+36,b+16),label,font=font(13,True),fill="#faead4",anchor="mm")
    rect((0,bar,vw,vh),INK,RULE)
    actions=["返回",room[-4],room[-3],"目录"] if mobile else ["返回书桌",room[-4],room[-3],"文字目录"]
    for i,label in enumerate(actions):
        a=(i+.5)*vw/4
        half = 28 if mobile else 53
        rect((a-half,bar+8,a+half,bar+52),None,RULE)
        caption((a-45,bar+8,a+45,bar+52),label,"#f3e7d3")
    if mobile:
        rect((0,vh-28,vw,vh),None,RULE)
        caption((0,vh-28,vw,vh),"系统安全区预留","#e2cbb2")
    rect((0,0,vw,vh),None,RULE,2)


def main():
    for room in ROOMS:
        index, title, caption, *_, palette = room
        colors = [tuple("#"+v for v in row.split()) for row in palette]
        im=Image.new("RGB",(1600,1180),"#eee6d7")
        d=ImageDraw.Draw(im)
        d.rectangle((0,0,1600,154),fill=INK)
        d.text((82,27),"立体手记   /   V18 三境构图基准",font=font(20),fill="#d9bf9d")
        d.text((80,65),title,font=font(44,True),fill="#f6e8d6")
        d.text((642,89),caption,font=font(21),fill="#ece0ca")
        d.text((1470,67),index,font=font(38),fill="#d2b792")
        d.text((82,174),"宽银幕 1440 × 900",font=font(22,True),fill=INK)
        d.text((1150,174),"掌中手账 390 × 844",font=font(22,True),fill=INK)
        viewport(d,(82,214,944,590),(1440,900),room,colors[4])
        viewport(d,(1150,214,286,619),(390,844),room,colors[4])
        d.text((82,820),"15:30 机位示意   ·   琥珀框标示候选触区   ·   底栏为等价点按入口",
               font=font(19),fill=INK)
        d.text((82,870),"七时段色阶    /    空间暗部   ·   主光   ·   实物材质   ·   阅读纸",
               font=font(21,True),fill=INK)
        d.line((82,909,1517,909),fill=RULE,width=2)
        for i,(clock,shades) in enumerate(zip(CLOCKS,colors)):
            x=82+i*204
            d.text((x,923),clock,font=font(17,True),fill=INK)
            for j,color in enumerate(shades):
                y=958+j*32
                d.rectangle((x,y,x+49,y+23),fill=color,outline=RULE)
                d.text((x+59,y),color.upper(),font=font(15),fill=INK)
        d.text((82,1115),"目标区由独立相机取景；实际可点击尺寸、暗部层次及文字对比度由原型实测。",
               font=font(17),fill=INK)
        im.save(OUT/f"{index}_{title}_七时段与构图.png",optimize=True)


if __name__=="__main__":
    main()
