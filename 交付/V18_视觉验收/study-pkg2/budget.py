import os,json,hashlib,re
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'site'))  # run after npm run build
b='dist/v18/study-blender'
glb=os.path.getsize(b+'/study-desktop.glb')
basis=sum(os.path.getsize(b+'/basis/'+f) for f in os.listdir(b+'/basis'))
scene=os.path.getsize(b+'/scene.json')
tot_lm=0
out={'periods':{}}
for p in ['late_night','predawn','morning','noon','afternoon','dusk','night']:
    lm=os.path.getsize(f'{b}/lm-{p}.webp'); tot_lm+=lm
    out['periods'][p]={'lightmap':lm,'firstLoad':glb+basis+scene+lm}
def size(p):
    t=0
    for r,d,f in os.walk(p):
        for x in f: t+=os.path.getsize(os.path.join(r,x))
    return t
out.update(lmTotal=tot_lm,glb=glb,basis=basis,scene=scene,studyBlenderDir=size(b),distTotal=size('dist'))
h=hashlib.sha256()
for r,d,f in sorted(os.walk('dist')):
    for x in sorted(f):
        p=os.path.join(r,x); h.update(p.replace(chr(92),'/').encode()); h.update(hashlib.sha256(open(p,'rb').read()).digest())
out['distSha256']=h.hexdigest()
idx=open('dist/index.html',encoding='utf8').read()
out['entry']=re.findall(r'assets/[^"\' ]+\.js',idx)[:3]
print(json.dumps(out,indent=1))
