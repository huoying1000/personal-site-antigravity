"""Physical dimensions shared by the ticket drawing and Blender mesh."""
from math import cos, pi, sin
from random import Random

INKS = {"qunqing":"#29467a","daiqing":"#284657","yanzhi":"#9e3b2e","mizong":"#382b24"}


def pigment(style, seed):
    family = ("qunqing" if seed%2 else "daiqing") if style=="bookplate" else (
        "yanzhi" if style=="postmark" else "mizong")
    rng = Random(seed)
    return family, INKS[family], round(rng.uniform(.70,1.),4), round(rng.uniform(.10,.30),4)


def ticket(seed):
    # Stratify the four dimensions and edge layouts, then assign by seed.
    styles = [(128, 43, "right", 10), (110, 52, "left", 7),
              (133, 49, "both", 9), (114, 40, "right", 6)]
    Random(1891).shuffle(styles)
    width, height, edges, count = styles[seed - 1891]
    rng = Random(seed)
    tear = width * (.72 + .06*rng.random())
    return dict(width=width, height=height, edges=edges, count=count,
                tear=tear, radius=.76+.15*rng.random())


def edge_rows(spec, steps=10):
    """Pairs of left and right edge coordinates for each horizontal mesh row."""
    w,h = spec["width"],spec["height"]
    edge_r = spec["radius"] * 1.35
    centres = [4.5+i*(h-9)/(spec["count"]-1) for i in range(spec["count"])]
    rows = [(0,2.4,w-2.4),(2.4,0,w)]
    for centre in centres:
        for i in range(steps+1):
            angle = pi*i/steps
            y = centre-edge_r*cos(angle)
            dent = edge_r*sin(angle)
            rows.append((y,dent if spec["edges"] in ("left","both") else 0,
                         w-dent if spec["edges"] in ("right","both") else w))
    return rows+[(h-2.4,0,w),(h,2.4,w-2.4)]


def hole_centres(spec):
    return [spec["height"]*part for part in (.20,.32,.44,.56,.68,.80)]
