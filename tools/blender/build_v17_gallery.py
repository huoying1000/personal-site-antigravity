"""Build the editable Gate A-2 still life and render the Gate A lighting control pair."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from bake_v17_plates import CACHE, OUT, SIZES, cycles, gobo, render, rig, setup_camera
from v17_gallery import build_gallery

def main():
    bpy.ops.wm.open_mainfile(filepath=str(CACHE/'desk-hero-book.blend'))
    build_gallery()
    cycles()
    gobo()
    scene=bpy.context.scene
    scene.cycles.samples=40
    scene.cycles.adaptive_threshold=.028
    views=json.loads((OUT/'layers-v17.json').read_text(encoding='utf8'))['views']
    output=CACHE/'gallery-control'
    output.mkdir(exist_ok=True)
    hero=[o for o in bpy.data.objects['Book_Pivot'].children_recursive if o.type in ('MESH','CURVE')]
    rig('afternoon')
    setup_camera(views,'wide')
    bpy.ops.wm.save_as_mainfile(filepath=str(CACHE/'desk-gallery.blend'))
    for period in ('afternoon','night'):
        rig(period)
        for fit,(width,height) in SIZES.items():
            setup_camera(views,fit)
            for layer in ('plate','poster'):
                for obj in hero: obj.hide_render=layer=='plate'
                render(output/f'{layer}-{period}-{fit}.png',width,height)
if __name__=='__main__': main()
