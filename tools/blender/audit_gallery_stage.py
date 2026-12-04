"""Build locally and run the Gate A route, pixel, protection and fallback checks."""
import argparse
import subprocess
import sys
from pathlib import Path
from contextlib import ExitStack
from check_v17_assets import serve
ROOT=Path(__file__).resolve().parents[2]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['12.5','12.6','12.7','12.8'])
    p.add_argument('--dist',type=Path)
    p.add_argument('--baseline',type=Path,default=ROOT/'回退预览/V16基线')
    args=p.parse_args()
    out=ROOT/'回退预览'/args.stage
    out.mkdir(parents=True,exist_ok=True)
    build=out/'build.log'
    if not args.dist:
        with build.open('w',encoding='utf8') as log:
            subprocess.run(['npm.cmd' if sys.platform=='win32' else 'npm','run','build'],cwd=ROOT/'site',stdout=log,stderr=subprocess.STDOUT,check=True)
    with ExitStack() as stack:
        baseline=serve(stack,args.baseline.resolve())
        candidate=serve(stack,(args.dist or ROOT/'site/dist').resolve())
        cmd=[sys.executable,'-X','utf8','-u',str(ROOT/'tools/v17_visual_audit.py'),'--stage',args.stage,
             '--baseline-url',baseline,'--candidate-url',candidate,'--out',str(out),'--routes',
             '--strict-delta','--check-parallax','--build-log',str(build)]
        subprocess.run(cmd,cwd=ROOT,check=True)
if __name__=='__main__':main()
