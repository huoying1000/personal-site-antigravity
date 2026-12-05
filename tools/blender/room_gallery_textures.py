"""Generate original, tileable colour and linear microrelief maps for the C2 room."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent / 'cache/room-gallery'
OUT.mkdir(exist_ok=True, parents=True)
rng = np.random.default_rng(6145)
n = 512
y, x = np.mgrid[:n, :n] / n
tau = 2*np.pi

def noise_grid(size):
    a = rng.integers(0,255,(size,size),dtype=np.uint8)
    img = Image.fromarray(np.tile(a,(3,3))).resize((3*n,3*n), Image.Resampling.BICUBIC)
    return np.array(img.crop((n,n,2*n,2*n)))/255-.5

def colour(name, base, variations):
    rgb = np.asarray(base) + variations[...,None]
    Image.fromarray(np.uint8(np.clip(rgb,0,255))).save(OUT/(name+'.png'),optimize=True)

def normal(name, height, strength):
    u = (np.roll(height,1,1)-np.roll(height,-1,1))*strength
    v = (np.roll(height,1,0)-np.roll(height,-1,0))*strength
    xyz = np.stack([u,-v,np.ones_like(u)],axis=2)
    xyz /= np.linalg.norm(xyz,axis=2,keepdims=True)
    Image.fromarray(np.uint8((xyz*.5+.5)*255)).save(OUT/(name+'.png'),optimize=True)

# A herringbone repeat is a diagonal staircase of four-block horizontal and vertical runs.
u,v=(x+y)*8,(x-y)*8
i,j=np.floor(u),np.floor(v)
row=(i+j)%8
horizontal=row<4
along=np.where(horizontal,u,v)
across=np.where(horizontal,v,u)
tile=np.where(horizontal,j,i)%16
run=np.where(horizontal,(i-row)%16,(j-(row-4))%16)
seed=np.sin(tile*414.4+run*12.7)*142.2
grain=np.sin(tau*(across*6+.24*np.sin(tau*along/8+seed)+.20*np.sin(across*tau+seed)))
end=np.where(horizontal,row,row-4)+(along%1)
gap=np.minimum.reduce([across%1,1-across%1,end,4-end])
seam=np.clip(1-gap/.055,0,1)
colour('marquetry',(144,103,72),grain*4+9*np.sin(seed)+noise_grid(45)*7-27*seam)
rough=.45+.07*grain
Image.fromarray(np.uint8(255*rough)).save(OUT/'marquetry-rough.png')
normal('marquetry-normal',grain*.13-seam*.5,.30)
warp=np.sin(tau*64*x); weft=np.sin(tau*68*y)
weave=warp*(.5+.4*weft)+weft*.55
colour('oat-flax',(216,207,192),weave*5+noise_grid(40)*6)
normal('flax-normal',weave,.25)
lime=noise_grid(25)+.30*noise_grid(96)+.16*np.sin(tau*(3*y+.25*np.sin(tau*x)))
normal('plaster-normal',lime,.72)
# Defocused, original silhouettes behind the glass; no photographic input.
im=Image.new('RGB',(256,256)); d=ImageDraw.Draw(im)
for k in range(256):
    t=k/255
    d.line((0,k,256,k), fill=tuple(int(a*(1-t)+b*t) for a,b in zip((125,166,180),(224,216,172))))
for k in range(42):
    px,py=rng.uniform(0,256),rng.uniform(10,265)
    d.line((0,260,px,py),fill=(142,161,140),width=2)
    for h in range(4):
        lx,ly=px+rng.normal(0,8),py+rng.normal(0,10)
        d.ellipse((lx-8,ly-4,lx+8,ly+4),fill=(152,174,145))
im.filter(ImageFilter.GaussianBlur(5)).save(OUT/'sky.png')
