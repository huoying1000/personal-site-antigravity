"""Use the existing G1 sampler. Preserve the expected rejection if Vite catches the bad import before a manifest exists."""
import json,sys,subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
sys.path.insert(0,str(Path('tools').resolve()))
import v18_perf_gate as gate
original=gate.build_manifest
def manifest(fault):
 if not fault:
  return original(False)
 with TemporaryDirectory(prefix='19.3b-r2-cal-',dir=gate.CACHE) as folder:
  command=['node','--input-type=module','-e',gate.g1_fixtures.MANIFEST_BUILD,folder,'bad']
  proc=subprocess.run(command,cwd=gate.ROOT/'site',capture_output=True,text=True,encoding='utf8')
  if proc.returncode==0:
   return gate.manifest_check(Path(folder)/'.vite/manifest.json')
  errors=(proc.stdout+proc.stderr)
  expected=[s.strip() for s in errors.splitlines() if 'RolldownError: First-screen static dependency: assets/vendor-three-core-' in s]
  if not expected: raise RuntimeError(errors)
  return dict(verdict='FAIL',reason=expected[0],exit=proc.returncode)
gate.build_manifest=manifest
raise SystemExit(gate.main())
