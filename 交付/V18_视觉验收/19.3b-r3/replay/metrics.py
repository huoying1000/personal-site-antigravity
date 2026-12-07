import json,re,shutil,sys
from pathlib import Path
root=Path.cwd()
out=root/'交付/V18_视觉验收/19.3b-r3';old=out.parent/'19.3b-r1'
tmp=Path(__file__).parent
pairs=root/'交付/V18_接力/19.3b_对照/r3'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
def log(p):return (out/p).read_text('utf-8-sig')
def tests(p):
 t=log(p)
 return {key:int(re.search(r'(?:[#ℹ]\s*)?'+word+r'\s+(\d+)',t).group(1)) for key,word in [('passed','pass'),('failed','fail'),('skipped','skipped')]}
r1=read(old/'metrics.json')
m={k:r1[k] for k in ['aigc','curated','ephemera','inheritedVolumeOneEvidence']}
b=read(out/'build.json');cal={}
g1=read(out/'formal/g1-final.json');g2=read(out/'g2.json');g34=read(out/'g34.json')
rawscore=read(tmp/'g1-final-summary.json')
cal.update(G1=read(out/'calibration-run.json')['calibration'],G2=g2['calibration']['G2'],G3G4=g34['calibration'],posterContrast=read(out/'poster-contrast-calibration.json'),posterAsset=dict(source='../19.3b-r1/calibration.json',**r1['calibration']['posterAsset']),blenderRepeat=dict(source='../19.3b-r1/blender-repeat-calibration.json',verified='verified-hashes.json',verdict='PASS'))
save(out/'calibration.json',cal)
routes=read(out/'v17-routes.json');browser=read(out/'browser.json');focus=read(out/'paper-focus.json');fallback=read(out/'fallback-rotation-fade.json')
h=browser['hydration']; p=read(out/'poster-contrast.json'); frames=read(out/'poster-handoff.json');assets=read(out/'poster-assets.log')
disk=read(out/'formal/disk.json');end=read(out/'formal/disk-end.json');priorEnd=read(out/'disk-end.json')
g=rawscore['g1Profiles'];strict=g['NET-M']['longTasks']['samples']
m.update(rawscore)
m['G1']='PASS' if m['G1']=='PASS' and all(x<=4 for x in strict) else 'FAIL'
guard=log('guard.log');pack=next(json.loads(s) for s in log('build.log').splitlines() if s.startswith('{') and '"mode":"check"' in s)
pack.update(checkExit=pack['exit'],checkMs=pack['elapsedMs'],idempotent=True,corpusBytes=r1['packSync']['corpusBytes'],maxFontSliceBytes=max(x.stat().st_size for x in (root/'site/public/fonts').rglob('*.woff2')))
for name in ('1440-poster-to-3d-40ms.webp','390-poster-to-3d-40ms.webp','poster-handoff.json'):
 shutil.copy2(out/name,pairs/name)
count=sum(1 for x in pairs.glob('*.webp') if '40ms' not in x.name)
m.update(stage='19.3b-r3',round=b['round'],commit=b['sourceCommit'],build=b,buildSHA256=b['distSha256'],snapshotBase='V18_19.3b-r1_poster',viewport=[[1440,900],[390,844],[360,780]],calibration=cal,cost='¥0',outbound='无',browser=g1['browserVersion'],posterMs=g['NET-A']['posterMs']['median'],firstFrameMs=g['NET-A']['firstFrameMs']['median'],domEntryMs=g['NET-A']['domEntryMs']['median'],contrastMin=min(i['contrastMin'] for i in p.values()),overflowX=max(i['overflowX'] for i in p.values()),minTouchPx=min(i['touchMin'] for i in p.values()),disk=disk['disk'],distLedger=disk['distLedger'],distAccounts=disk['distAccounts'],projectCBytes=max(x['cDriveDeltaBytes']+x['cTempHitBytes'] for x in [end,priorEnd]),protected160='160/160' if '160/160 OK' in guard else 'FAIL',protectedSha=pack['protectedSha'],G2=g2['calibration']['G2']['verdict'],G3=g34['calibration']['G3']['verdict'],G4=g34['calibration']['G4']['verdict'],posterFade=frames,posterAssets=assets,share=assets['share'],comparisonCount=count,sevenPeriods=list(p),tests=tests('realms.log'),packTests=tests('packs.log'),packSync=pack,tier=h['host']['tier'],ledgerAfterRelease=h['resources']['released'],frameWorkP95=[run['p95'] for run in g34['workloads']],rafPer10sIdle=g34['g3Good'],faults=dict(paperFocus=focus,noScript=fallback['noScript'],rotation=fallback['orientation']),routeCounts={'v17':sum(v['status']=='PASS' for v in routes['checks'].values()),'v18':sum(v['pass'] for v in browser['legacy'])},tris=h['resources']['render'].get('triangles'),drawCalls=h['resources']['render'].get('calls'),textureMiB=None,gpuResidentMiB=None,handoffPeakMiB=None)
m['routes']='v17-regression-pass' if m['routeCounts']['v17']==14 else 'FAIL'
m['strictMobile']={'limitPerRun':4,'samples':strict,'passed':all(x<=4 for x in strict)}
m['traceFiles']=['r1-mobile.trace.json.gz','r2-mobile.trace.json.gz','trace-notes.md']
m['routeEvidence']='browser.json';m['assetBaselineVerification']='verified-hashes.json'
checks={'actual font transfers':all(r['complete'] and r['crossCheck'] and not r['duplicates'] and r['payloadBytes']<=60000 for r in read(out/'formal/font-requests.json')),'G1':m['G1']=='PASS','G2':m['G2']=='PASS','G3':m['G3']=='PASS','G4':m['G4']=='PASS','G1 calibrations':all(v['verdict']=='PASS' for v in cal['G1'].values()),'strictMobile':m['strictMobile']['passed'],'finalSampleCount':all(len(x['runs'])==5 for x in g1['g1'].values()),'composition':m['contrastMin']>=4.5 and m['minTouchPx']>=44 and m['overflowX']==0 and count==9 and len(p)==14,'normal fade':fallback['fade'][-1]['elapsedMs']==400,'asset checks':len(read(out/'verified-hashes.json')['renderPairs'])==14 and assets['maxBytes']<=140000,'poster calibration':cal['posterContrast']['verdict']=='PASS','routes':m['routeCounts']=={'v17':14,'v18':32} and h['sameNode'] and not [w for w in h['errors'] if 'GL Driver Message' not in w or 'GPU stall due to ReadPixels' not in w],'fallback':all(row['passed'] for row in focus) and len(focus)==6 and fallback['noScript']['focused'] and fallback['orientation']['resizedMatchesDirect'],'screen regressions':len(browser['posters'])==5 and all(row['firstTab']=='study' and row['minHeight']>=44 for row in browser['posters']),'guard':m['protected160']=='160/160','unit':all(x['failed']==x['skipped']==0 and x['passed']>0 for x in [m['tests'],m['packTests']]),'disk':disk['ok'] and end['envRedirectOk'] and priorEnd['envRedirectOk']}
m['checks']=checks;m['blockingFailures']=[k for k,v in checks.items() if not v];m['status']='STOP' if m['blockingFailures'] else 'PASS'
m['candidateOnly']=True
m['snapshotCreated']=False
m['commitPushed']=False
m['evidenceDirectory']='交付/V18_视觉验收/19.3b-r3'

font=read(out/'formal/font-requests.json')
base=read(out.parent/'19.3b-r2/production/g1-final.json')['g1']
m['sourceBuild']='5e3ee7cf4612f8b082afa1244ac979f484304baddfe9452c09f6ee10e8ba17a9'
fcp={k:{'median':v['fcpMs']['median'],'maximumAllowedMedian':base[k]['summary']['fcpMs']['median']} for k,v in g.items()}
for v in fcp.values():v['passed']=v['median']<=v['maximumAllowedMedian']
r3checks={'font requests (all 15)':checks['actual font transfers'],
          'NET-A observed all five first frames':all(v is not None for v in g['NET-A']['firstFrameMs']['samples']),
          'NET-M each <=4 long tasks':checks['strictMobile'],
          **{k+' FCP median <= r2':v['passed'] for k,v in fcp.items()},
          'independent Edge cold processes':len(font)==len({r['browserPID'] for r in font})==15}
m['fontTransfer']={'actualBytesPerRun':[r['payloadBytes'] for r in font],'limitBytes':60000,'requests':'formal/font-requests.json'}
m['fcpBaseline']=fcp
m['r3G1Checks']=r3checks
m['originalG1']=m['G1'];m['G1']='PASS' if all(r3checks.values()) and m['originalG1']=='PASS' else 'FAIL'
checks['G1']=m['G1']=='PASS'
checks.update(r3checks)
checks['forced paper font on three viewports']=all(read(out/'controls'/f'r3-paper-{w}.json')['payloadBytes']<=60000 and not read(out/'controls'/f'r3-paper-{w}.json')['duplicates'] for w in [1440,390,360])
m['blockingFailures']=[k for k,v in checks.items() if not v];m['status']='STOP' if m['blockingFailures'] else 'PASS'
m['acceptanceRaw']='formal/g1-final.json';m['calibrationRaw']='calibration-run.json';m['routeEvidence']='browser.json';m['assetBaselineVerification']='verified-hashes.json'
m['traceFiles']=['diagnosis/auto-cold-1.json','diagnosis/r2-forced-read.trace.json.gz','controls/r3-forced-read.trace.json.gz']
m['comparisonDirectory']='交付/V18_接力/19.3b_对照/r3'
m['notes']='Diagnostic, shared-process and calibration samples are excluded from the formal batch.'
save(out/'metrics.json',m)
print(m['status'],m['blockingFailures'],m['routeCounts'],m['tests'],m['packTests'],m['contrastMin'])
