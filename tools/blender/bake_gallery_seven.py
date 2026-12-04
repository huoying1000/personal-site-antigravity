"""Bake seven exposures from the editable gallery. Preserve the Gate A camera and light directions."""
import json
import sys
import time
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bake_v17_plates import CACHE,OUT,QA,SIZES,cycles,setup_camera,rig,render,write_lighting,write

def main():
    bpy.ops.wm.open_mainfile(filepath=str(CACHE/'desk-gallery.blend'))
    profiles=json.loads(Path(__file__).with_name('gallery-lights.json').read_text())
    scene=bpy.context.scene
    cycles()
    scene.cycles.samples=64
    scene.cycles.adaptive_threshold=.022
    scene.cycles.max_bounces=10
    scene.cycles.diffuse_bounces=6
    views=json.loads((OUT/'layers-v17.json').read_text(encoding='utf8'))['views']
    lighting=json.loads((OUT/'lighting-v17.json').read_text(encoding='utf8'))
    heroes=[o for o in bpy.data.objects['Book_Pivot'].children_recursive if o.type in ('MESH','CURVE')]
    directory=CACHE/'gallery-seven'
    directory.mkdir(exist_ok=True)
    info={}
    frames=[]
    for period,values in profiles.items():
        info[period]=rig(period,profiles)
        info[period]['westPortal']={'watts':values['portal'],'diameterM':.52,
            'position':[-.51,.44,-.16],'target':[-.13,.07,-.18],'rgbLinear':info[period]['sky']['rgbLinear']}
        for fit,(width,height) in SIZES.items():
            setup_camera(views,fit)
            for layer in ('plate','poster'):
                for obj in heroes: obj.hide_render=layer=='plate'
                name=f'{layer}-{period}-{fit}.png'
                start=time.monotonic()
                render(directory/name,width,height)
                frames.append(dict(file=name,seconds=round(time.monotonic()-start,3)))
    lighting.update(version=2,profiles=info)
    write_lighting(OUT/'lighting-v17.json',lighting)
    rig('afternoon',profiles);setup_camera(views,'wide')
    bpy.ops.wm.save_as_mainfile(filepath=str(CACHE/'desk-gallery-seven.blend'))
    dest=QA/'12.6'
    dest.mkdir(exist_ok=True)
    write(dest/'cycles.json',dict(version=bpy.app.version_string,device=scene.cycles.device,
        samples=scene.cycles.samples,bounces=[10,6],look=scene.view_settings.look,
        exposure=scene.view_settings.exposure,rig=profiles,frames=frames))
if __name__=='__main__':main()
