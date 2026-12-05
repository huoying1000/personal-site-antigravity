"""Capture the mounted board in production Edge at the seven shared clock anchors."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from check_v17_pinboard import CLOCKS
from check_v17_yarn import board
from site_audit import Audit, launch, local_url
from v17_visual_audit import contrast


def compare_gate_d(raw, out, frames):
    original = json.loads((raw.parent/'15.4-folder.json').read_text(encoding='utf8'))
    sheet = Image.new('RGB',(1684,772),'#292420')
    draw = ImageDraw.Draw(sheet)
    for i,(key,period) in enumerate((('01-052-day','afternoon'),('02-052-night','night'))):
        tag = '1440-'+period
        old_state = original['pairs'][key][1]
        assert old_state['eye']==frames[tag]['camera'] and old_state['clock']==frames[tag]['clock']
        assert old_state['viewport']==dict(width=1440,height=900) and float(old_state['angle'])==0
        before = Image.open(raw/(key+'-gate-d-canvas.png'))
        after = Image.open(out/(tag+'.png'))
        assert before.size==after.size
        for j,(im,label) in enumerate(((before,'Gate D'),(after,'15.6'))):
            im.thumbnail((832,352),Image.Resampling.LANCZOS)
            x,y=6+j*842,5+i*384
            draw.text((x,y),f'{label}   /   052   /   {old_state["clock"]}   /   1440 x 900',fill='#f2e9db')
            sheet.paste(im,(x,y+21))
    sheet.save(out/'gate-d-lighting.jpg',quality=94,subsampling=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate-url', required=True, type=local_url)
    parser.add_argument('--stage', choices=('15.5', '15.6'), required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--gate-d-frames', type=Path, help='Frozen Gate D folder/raw directory')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    audit = Audit(SimpleNamespace(url=args.candidate_url, baseline_url=None, out=args.out))
    report = {}
    sheet = Image.new('RGB', (1500, 3*244), '#302a26')
    draw = ImageDraw.Draw(sheet)
    with sync_playwright() as pw:
        audit.browser, exe = launch(pw.chromium, None)
        report['browser'] = [exe, audit.browser.version]
        report['frames'] = {}
        for i, (width, clock) in enumerate([(1440,c) for c in CLOCKS]+[(390,'night'),(360,'night')]):
            name = f'{width}-{clock}'
            audit.current = name
            with audit.page(width) as page:
                canvas = board(audit,page,'052',clock)
                state = canvas.evaluate("""c=>({camera:c.dataset.mapCamera,clock:c.dataset.lightTime,
                    css:[c.clientWidth,c.clientHeight], buffer:[c.width,c.height],
                    construction:JSON.parse(c.dataset.mapConstruction),rig:JSON.parse(c.dataset.lightApplied)})""")
                assert state['clock'] == CLOCKS[clock]
                craft = state['construction']
                assert craft['linen'] == dict(colorSize=1024,normalSize=1024,roughness=.88)
                assert craft['inlays']==craft['rails']==4
                assert [c['tiltDeg'] for c in craft['cards']] == [-1.6,1.2,-.8,1.5]
                assert all(c['thicknessMm']==3.5 and c['texture']==1024 for c in craft['cards'])
                image = Image.open(BytesIO(canvas.screenshot(path=args.out/(name+'.png'),scale='device'))).convert('RGB')
                state['measure'] = contrast(image)
                report['frames'][name] = state
                image.thumbnail((496,215),Image.Resampling.LANCZOS)
                x,y=i%3*500,i//3*244
                sheet.paste(image,(x,y+23))
                draw.text((x+7,y+5),f'{name}   {state["measure"]["ratio"]:.2f}:1',fill='#eee6d9')
                print(name, state['measure']['ratio'],flush=True)
        audit.browser.close()
    sheet.save(args.out/'contact.jpg',quality=91)
    if args.gate_d_frames:
        compare_gate_d(args.gate_d_frames,args.out,report['frames'])
    for k in ('errors','warnings','pageErrors','externalRequestLog'):
        report[k]=audit.report[k]
    (args.out/'linen.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    assert not any(report[k] for k in ('errors','warnings','pageErrors','externalRequestLog'))
    if args.stage=='15.6':
        for name,state in report['frames'].items():
            assert .88<=state['rig']['lamp']['penumbra']<=.95
            if name.endswith('-night') or name.endswith('-late_night'):
                assert 6<=state['measure']['ratio']<=16,(name,state['measure'])


if __name__=='__main__':
    main()
