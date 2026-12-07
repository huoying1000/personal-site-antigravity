from pathlib import Path
from statistics import median
import json,re,hashlib
out=Path('交付/V18_视觉验收/19.3b-探测对照');stage=out.parent/'19.3b-r4'
def rd(n):return json.loads((out/n).read_text('utf-8-sig'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
m=rd('../19.3b-r3/metrics.json')
for k in ('fcpBaseline','r3G1Checks','originalG1','candidateOnly','snapshotCreated','commitPushed','fontTransfer','notes','strictMobile','checks','blockingFailures','traceFiles'):m.pop(k,None)
score=rd('formal/score.json');g2=rd('g2.json');g34=rd('g34.json');budget=rd('disk-after.json');watch=rd('disk-watch-after.json');fade=rd('poster-handoff.json');cal=rd('timing-calibration.json')['scores']
m['calibration']['G1'].update(cal);m['calibration']['G2']=g2['calibration']['G2'];m['calibration']['G3G4']=g34['calibration'];save(out/'calibration.json',m['calibration'])
profiles={p:r['summary'] for p,r in score['profiles'].items()};bytes_={}
for p,r in score['profiles'].items():
 vals=[x['bytes'] for x in r['runs']];stats={k:max(z[k] for z in vals) for k in vals[0]}
 bytes_[p]=dict(max=stats,limits=r['limitsBytes'],runs=vals,failures=[k for k,v in stats.items() if v>r['limitsBytes'][k]])
def ut(name):
 s=(out/name).read_text('utf-8-sig')
 return {k:int(re.search(r'\b'+word+r'\s+(\d+)',s).group(1)) for k,word in [('passed','pass'),('failed','fail'),('skipped','skipped')]}
tests=ut('test-realms.log');packs=ut('test-packs.log')
guard=all('160/160 OK' in (out/n).read_text('utf-8-sig') for n in ['guard-protected.log','guard-python.log'])
software=rd('software/raw.json')
data={}
for rev in ['19.3a','r3']:
 rows=[r for r in software if r['revision']==rev];data[rev]=dict(detected=sum(r['raw'].get('canvasFirstMarkedMs') is not None for r in rows),completed=sum(r['raw']['firstFrameMs'] is not None for r in rows),fiveMedianMs=median(r['firstFrameForMedianMs'] for r in rows),chargedTimesMs=[r['firstFrameForMedianMs'] for r in rows],tiers=[r['raw']['diagnostic']['host']['probe']['grade'] for r in rows])
history=rd('../19.3b-同协议/raw.json');r3old=[r for r in history if r['revision']=='r3' and r['profile']=='NET-A'];priorMissing=next(r for r in r3old if not r['metrics']['firstFrameMs'])
def paths(r):return sorted(x['name'] for x in r['resources'])
for r in software:
 if r['revision']=='r3' and r['raw']['firstFrameMs'] is None:
  assert paths(r['raw'])==paths(priorMissing['metrics'])
past=[r['metrics']['firstFrameMs'] if r['metrics']['firstFrameMs'] is not None else 6000 for r in r3old]
p=profiles['NET-A'];m.update(stage='19.3b-r4',round='hardware-01',commit='f7a760bdb728b1ec6a86af76afac91b7d585e867',browser=rd('formal/process.json')['browser']['product'],G1=score['G1'],G2=g2['calibration']['G2']['verdict'],G3=g34['calibration']['G3']['verdict'],G4=g34['calibration']['G4']['verdict'],g1Profiles=profiles,g1Failures={p:[k for k,v in r['checks'].items() if not v] for p,r in score['profiles'].items()},firstScreenBytes=bytes_,posterMs=p['posterMs']['median'],firstFrameMs=p['firstFrameMs']['median'],domEntryMs=p['domEntryMs']['median'],frameWorkP95=[r['p95'] for r in g34['workloads']],rafPer10sIdle=g34['g3Good'],posterFade=fade,tests=tests,packTests=packs,protected160='160/160' if guard else 'FAIL',disk=budget['disk'],distLedger=budget['distLedger'],distAccounts=budget['distAccounts'],projectCBytes=watch['cDriveDeltaBytes']+watch['cTempHitBytes'],strictMobile={'samples':profiles['NET-M']['longTasks']['samples'],'limitPerRun':4},protocolAdjustments=1,productEditsThisDispatch=0,softwareComparison=data,historicalNETA={'timesMs':past,'timeoutChargedMedianMs':median(past),'recordedGLRenderer':False,'matchingResourceListForBothCurrentPaperSamples':True},renderer=rd('hardware-identity/raw.json')[0]['raw']['diagnostic']['info'],fontTransfer='formal/fonts.json',acceptanceRaw='formal/raw.json',calibrationRaw='timing-calibration.json',routeEvidence='../19.3b-r3/browser.json',assetBaselineVerification='../19.3b-r3/verified-hashes.json',evidenceDirectory=str(out),snapshotName='V18_19.3b-r4_poster',snapshotBase='V18_19.3b-r1_poster')
checks={'G1 including font bytes and five actual frames':score['G1']=='PASS','G2':m['G2']=='PASS','G3':m['G3']=='PASS','G4':m['G4']=='PASS','calibration':all(x['verdict']=='PASS' for x in cal.values()),'hardware':score['allHardware'],'guard':guard,'unit':tests=={'passed':22,'failed':0,'skipped':0} and packs=={'passed':18,'failed':0,'skipped':0},'fade':all(x['events'][-1]['duration']==400 for x in fade),'asset equivalence':rd('builds.json')['r3']['sha256']==m['buildSHA256'],'nine paired images':len(rd('thumbnail-sources.json')['sources'])==9,'disk':budget['ok'] and watch['envRedirectOk'] and m['projectCBytes']<=1000000}
m['checks']=checks;m['blockingFailures']=[k for k,v in checks.items() if not v];m['status']='FAIL' if m['blockingFailures'] else 'PASS'
save(out/'metrics.json',m)
if m['status']=='PASS':
 stage.mkdir(exist_ok=True);save(stage/'metrics.json',m)
print(m['status'],m['blockingFailures'])

