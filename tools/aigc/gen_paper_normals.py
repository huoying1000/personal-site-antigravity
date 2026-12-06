"""Build periodic height fields; encode OpenGL tangent-space normals."""
import numpy as np
from PIL import Image
from _common import PUBLIC, parser, record, register, rng, save, webp

MATERIALS = {"paper-cotton": (.20,3,1851), "paper-laid": (.20,3,1852),
             "linen": (.10,8,1853), "kraft": (.25,5.5,1854)}


def field(name, seed):
    random = rng(seed)
    n = 512
    y,x = np.indices((n,n))*2*np.pi/n
    f = np.fft.fftfreq(n)*2*np.pi
    def fiber(sx,sy):
        noise = np.fft.fft2(random.normal(size=(n,n)))
        filtered = np.fft.ifft2(noise*np.exp(-.5*((f[None,:]*sx)**2+(f[:,None]*sy)**2))).real
        return filtered/filtered.std()
    if name=="paper-cotton":
        height = .4*fiber(4,1.8)+.3*fiber(2,5)+1.2*fiber(15,14)
    elif name=="paper-laid":
        height = np.sin(32*y)+.32*np.cos(8*x)+.50*fiber(1.9,5)+.14*fiber(5,2)
    elif name=="linen":
        warp,weft = np.cos(32*x),np.cos(32*y)
        height = warp+weft+.75*np.sin(16*x)*np.sin(16*y)+.22*fiber(2.5,13)
    else:
        height = .65*fiber(12,2.8)+.36*fiber(16,5)+1.9*fiber(19,16)+.44*fiber(2.4,12)+.6*np.cos(3*x+2*np.sin(y))
    dx = (np.roll(height,-1,1)-np.roll(height,1,1))/2
    dy = (np.roll(height,-1,0)-np.roll(height,1,0))/2
    slope = np.hypot(dx,dy)
    scale = np.tan(np.deg2rad(MATERIALS[name][1]))/slope.mean()
    normal = np.stack((-dx*scale,dy*scale,np.ones_like(dx)),axis=-1)
    return normal/np.linalg.norm(normal,axis=2,keepdims=True)


def decoded(image):
    raw = np.asarray(image.convert("RGB"),dtype=float)/127.5-1
    return raw/np.linalg.norm(raw,axis=2,keepdims=True)


def measure(normal, truth):
    def angle(cosine):
        return float(np.rad2deg(np.arccos(np.clip(cosine,-1,1))).mean())
    def seam(axis):
        grid = normal.swapaxes(0,axis)
        return float(np.abs(grid[0]-grid[-1]).mean()/np.abs(np.diff(grid,axis=0)).mean())
    return dict(slopeDeg=angle(normal[:,:,2]), errorDeg=angle((normal*truth).sum(2)),
                seamRows=seam(0), seamColumns=seam(1))


def generate(root):
    records = []
    for name,(meters,angle,seed) in MATERIALS.items():
        truth = field(name,seed)
        # Opposing chroma blocks need the same boundary profile before lossy 4:2:0 encoding.
        prepared = truth.copy()
        for axis in (0, 1):
            grid = prepared.swapaxes(0, axis)
            boundary = (grid[0]+grid[-1])/2
            for offset in range(8):
                weight = max(0, (offset-4)/4)
                for index in (offset, -1-offset):
                    grid[index] = weight*grid[index]+(1-weight)*boundary
        prepared /= np.linalg.norm(prepared, axis=2, keepdims=True)
        image = Image.fromarray(np.rint((prepared+1)*127.5).astype("uint8"))
        data,q = webp(image,(512,512),90,80,110000)
        path = PUBLIC/"normals"/(name+"-n.webp")
        save(root/path,data)
        records.append(record(root,__file__,f"aigc-normal-{name}-{seed}",seed,
                              dict(meters=meters,targetSlopeDeg=angle,quality=q),[path]))
    register(root,records)


if __name__=="__main__":
    generate(parser().parse_args().root)
