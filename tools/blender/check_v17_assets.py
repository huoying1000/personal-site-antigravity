"""Verify the offline asset stage in a local production build; runtime integration is phase 12."""
import argparse
import hashlib
from contextlib import ExitStack
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
from threading import Thread

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from site_audit import launch
from v17_visual_audit import contrast, structure_delta

QA = ROOT / "交付/V17_视觉验收"

class QuietFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def serve(stack, path):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietFiles, directory=str(path)))
    Thread(target=server.serve_forever, daemon=True).start()
    stack.callback(server.server_close)
    stack.callback(server.shutdown)
    return f"http://127.0.0.1:{server.server_port}/"

def check(stage):
    digest=hashlib.sha256((ROOT/'site/public/v17/desk-v17.glb').read_bytes()).hexdigest()
    out=ROOT/'回退预览'/('audit-'+stage+'-'+digest[:8])
    out.mkdir(exist_ok=True,parents=True)
    build=out/'build.log'
    with build.open('w',encoding='utf8') as f:
        subprocess.run(['npm.cmd' if sys.platform=='win32' else 'npm','run','build'],
                       cwd=ROOT/'site',stdout=f,stderr=subprocess.STDOUT,check=True)
    dist=ROOT/'site/dist'
    with ExitStack() as stack:
        base=serve(stack, ROOT/'回退预览/V16基线')
        current=serve(stack,dist)
        # Browser imports the locked local Three.js copy. Only a loopback test harness serves modules.
        modules=serve(stack,ROOT/'site/node_modules/three')
        with sync_playwright() as p:
            browser,_=launch(p.chromium,None)
            page=browser.new_page()
            page.route(modules+'**',lambda route: route.fulfill(response=route.fetch(),headers={'Access-Control-Allow-Origin':'*','Content-Type':'text/javascript'}))
            page.route(current+'asset-test',lambda route:route.fulfill(content_type='text/html',body=
                       '<script type="importmap">'+json.dumps({'imports':{'three':modules+'build/three.module.js','three/addons/':modules+'examples/jsm/'}})+'</script>'))
            page.goto(current+'asset-test')
            data=page.evaluate("""async () => {
                const T=await import('three');
                const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
                const cfg=await (await fetch('/v17/layers-v17.json')).json();
                const r=await fetch('/v17/desk-v17.glb'), buf=await r.arrayBuffer();
                const t=performance.now(), gltf=await new GLTFLoader().parseAsync(buf,location.href);
                gltf.scene.updateMatrixWorld(true);
                const nodes=new Map();
                gltf.scene.traverse(o=>{const i=gltf.parser.associations.get(o)?.nodes;
                    if(i!=null)nodes.set(gltf.parser.json.nodes[i].name,o)});
                const pivot=nodes.get('P110_Card_Hinge');
                const pos=pivot.getWorldPosition(new T.Vector3());
                const errors={};
                for(const [fit,v] of Object.entries(cfg.views)){
                    const cam=new T.PerspectiveCamera(v.fov,v.canvas[0]/v.canvas[1],.005,10);
                    cam.position.fromArray(v.camera.position);cam.up.fromArray(v.camera.up);
                    cam.lookAt(...v.camera.target);cam.updateMatrixWorld();
                    errors[fit]=Object.fromEntries(Object.entries(v.anchors).map(([k,a])=>{
                        const pt=new T.Vector3(...a.world).project(cam);
                        return [k,Math.hypot((pt.x+1)*v.canvas[0]/2-a.pixel[0],(1-pt.y)*v.canvas[1]/2-a.pixel[1])]}));
                }
                let triangles=0; gltf.scene.traverse(o=>{if(o.isMesh)triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3});
                return {bytes:buf.byteLength, triangles, nodes:nodes.size, parseMs:performance.now()-t,
                    sinceNavigationMs:performance.now(), pivot:pos.toArray(), pivotError:pos.distanceTo(new T.Vector3(...cfg.views.wide.anchors.hinge.world)),
                    anchorErrorsPx:errors, missingDepth:cfg.staticDepthNodes.filter(n=>!nodes.has(n)),
                    bookNodes:cfg.bookNodes.filter(n=>nodes.has(n)).length,
                    popup:['Popup back | portal','Popup middle | arch','Popup front | crest','Ribbon_Bookmark_Primary','Ribbon_Bookmark_Secondary'].map(n=>[n,nodes.has(n)]),
                    browser:navigator.userAgent};
            }""")
            if stage=='11.4':
                data['browserMedia']=page.evaluate("""async () => {
                    const rows=[];
                    for(const fit of ['wide','narrow']){
                        const size=fit==='wide'?[2480,1334]:[1086,960];
                        for(const time of ['dawn','noon','afternoon','dusk','night']){
                            for(const kind of ['poster','plate']){
                                const file=kind+'-'+time+'-'+fit+'.webp';
                                const r=await fetch('/v17/plates/'+file);
                                const blob=await r.blob();
                                const start=performance.now();
                                const bitmap=await createImageBitmap(blob);
                                if(!r.ok || bitmap.width!==size[0] || bitmap.height!==size[1])throw Error(file);
                                rows.push({file,bytes:blob.size,width:bitmap.width,height:bitmap.height,decodeMs:performance.now()-start});
                                bitmap.close();
                            }
                        }
                    }
                    return rows;
                }""")
            browser.close()
        if data['missingDepth'] or data['pivotError']>.00001 or max(max(a.values()) for a in data['anchorErrorsPx'].values())>.06:
            raise ValueError(data)
        if stage!='11.2' and (not all(v for _,v in data['popup']) or data['bytes']>=2800000):
            raise ValueError(data)
        subprocess.run([sys.executable,'-X','utf8',str(ROOT/'tools/v17_visual_audit.py'),'--stage',stage,
                       '--baseline-url',base,'--candidate-url',current,'--out',str(out),'--routes','--build-log',str(build)],cwd=ROOT,check=True)
    audit=json.loads((out/'v17_audit_report.json').read_text(encoding='utf8'))
    data['glbSHA256']=digest
    data['productionCheck']={k:audit[k] for k in ('verdict','issues','routes','V07') if k in audit}
    data['productionCapturePairs']=len(audit['captures'])
    data['scope']='New model decoded with real GLTFLoader. Production routes still use V16; browser visual change awaits 12.1.'
    if stage=='11.4':
        results={}
        for fit in ('wide','narrow'):
            for clock,key in [('afternoon','day'),('night','night')]:
                ref=Image.open(ROOT/f'site/public/v14/poster-{key}-{fit}.webp').convert('RGB')
                im=Image.open(dist/f'v17/plates/poster-{clock}-{fit}.webp').convert('RGB')
                results[f'{clock}-{fit}']={'V02':contrast(im),'offlineDeltaFromV14Poster':structure_delta(ref,im)}
        assert min(v['offlineDeltaFromV14Poster'] for v in results.values())>=.18, results
        data['offlinePoster']=results
        assert min(v['V02']['ratio'] for v in results.values())>=4.5, results
    (QA/f'{stage}_asset-check.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print(json.dumps({k:data[k] for k in ('bytes','triangles','anchorErrorsPx','productionCapturePairs')},ensure_ascii=False))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('stage',choices=['11.2','11.3','11.4'])
    check(ap.parse_args().stage)
