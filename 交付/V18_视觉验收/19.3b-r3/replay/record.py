from pathlib import Path
from urllib.parse import urlsplit
import json
def save(path,value):
 Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
class Wire:
 def __init__(self,cdp):
  self.rows={}
  self.base=None
  self.pending={}
  def request(e):
   r=e['request']
   if self.base is None and e['type']=='Document':self.base=e['timestamp']
   self.rows[e['requestId']]=dict(id=e['requestId'],url=r['url'],type=e['type'],initiator=e['initiator'],start=e['timestamp'],mode=r.get('referrerPolicy'),priority=r.get('initialPriority'),dataBytes=0)
   if e['requestId'] in self.pending:self.rows[e['requestId']]['requestHeaders']=self.pending.pop(e['requestId'])
  def extra(e):
   h={k:v for k,v in e['headers'].items() if k.lower() in ('origin','sec-fetch-mode','sec-fetch-dest','sec-fetch-site','cookie')}
   if 'cookie' in h: h['cookie']=('r3test=1' in h['cookie'])
   if 'Cookie' in h: h['Cookie']=('r3test=1' in h['Cookie'])
   if e['requestId'] in self.rows:self.rows[e['requestId']]['requestHeaders']=h
   else:self.pending[e['requestId']]=h
  def update(e,patch):
   if e['requestId'] in self.rows:self.rows[e['requestId']].update(patch)
  def data(e):
   if e['requestId'] in self.rows:self.rows[e['requestId']]['dataBytes']+=e['dataLength']
  def finish(e):
   update(e,dict(finish=e['timestamp'],wireBytesWithHeaders=e['encodedDataLength']))
  def response(e):
   r=e['response'];update(e,dict(response=e['timestamp'],status=r['status'],length=r['headers'].get('Content-Length',r['headers'].get('content-length')),fromDiskCache=r.get('fromDiskCache'),protocol=r.get('protocol')))
  for name,fn in [('requestWillBeSent',request),('requestWillBeSentExtraInfo',extra),('responseReceived',response),('dataReceived',data),('loadingFinished',finish),('loadingFailed',lambda e:update(e,dict(error=e['errorText'])))]:
   cdp.on('Network.'+name,fn)
 def report(self):
  rows=list(self.rows.values())
  for r in rows:
   for k in ['start','finish','response']:
    if k in r:r[k+'MsAfterDocumentRequest']=round((r[k]-self.base)*1000,3)
  return rows

