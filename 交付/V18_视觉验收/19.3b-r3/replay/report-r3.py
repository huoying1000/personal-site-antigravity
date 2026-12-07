from pathlib import Path
from collections import Counter
from hashlib import sha256
from PIL import Image,ImageChops
import json
e=Path('交付/V18_视觉验收/19.3b-r3')
pairs=Path('交付/V18_接力/19.3b_对照/r3')
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def table(headers,rows):
 return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [headers,['---']*len(headers),*rows])
def fmt(v):
 return '—' if v is None else f'{v:.1f}'.rstrip('0').rstrip('.')
m=read(e/'metrics.json');raw=read(e/'formal/g1-final.json');fonts=read(e/'formal/font-requests.json')
g=m['g1Profiles']; rows=[]
for r in fonts:
 n=r['profile'];idx=r['sample'];a=raw['g1'][n]['runs'][idx-1]
 rows.append([n,idx,r['browserPID'],fmt(a['fcpMs']),fmt(a['posterMs']),fmt(a['domEntryMs']),fmt(a['firstFrameMs']),a['longTasks'],len(r['requests']),r['payloadBytes'],len(r['duplicates'])])
summary=table(['档案','FCP 中位数 / r2 基线 ms','海报 ms','入口 ms','3D 接替 ms','CLS','长任务'],[[n,f"{fmt(g[n]['fcpMs']['median'])} / {fmt(v['maximumAllowedMedian'])}",*[fmt(g[n][k]['median']) for k in ['posterMs','domEntryMs','firstFrameMs']],str(g[n]['cls']['median']),fmt(g[n]['longTasks']['median'])] for n,v in m['fcpBaseline'].items()])
fn=table(['网络档','次','Edge PID','FCP ms','海报 ms','入口 ms','3D 接替 ms','长任务','字体请求','字体 B','重复 URL'],rows)
controls=[read(e/'controls'/f'r3-paper-{w}.json') for w in [1440,390,360]]
proof=table(['档案','宽 × 高','纸本请求数','字体净荷 B','重复 URL','完整宋体表'],[[r['state']['tier'],' × '.join(map(str,r['viewport'])),r['fontFiles'],r['payloadBytes'],len(r['duplicates']),r['state']['full']] for r in controls])
notes=read(e/'diagnosis/auto-cold-1.json')
cal=read(e/'calibration.json')['G1']
def val(o):
 if 'median' in o:return fmt(o['median'])
 return o['verdict']
calrows=table(['项目','好样本组 1 / 2','坏样本','校准'],[[k,' / '.join(val(r) for r in v['good']),val(v['bad']) if v.get('bad') else '—',v['verdict']] for k,v in cal.items()])
compare={}
for path in sorted(pairs.glob('*.webp')):
 if '40ms' in path.name:continue
 with Image.open(path) as c,Image.open(pairs.parent/'r2'/path.name) as prev:
  c.load();prev.load()
  eq=c.size==prev.size and not ImageChops.difference(c.convert('RGB'),prev.convert('RGB')).getbbox()
  compare[path.name]=dict(size=c.size,pixelsEqualToR2=eq,candidateSHA256=sha256(path.read_bytes()).hexdigest())
assert len(compare)==9
(e/'comparisons.json').write_text(json.dumps(compare,indent=2)+'\n','utf8')
same=read(e/'controls/same-capture-pixels.json')
link='../../V18_接力/19.3b_对照/r3/'
pics='\n'.join('- ['+name+']('+link+name+')' for name in compare)
gates=table(['项目','结果'],[[k,'PASS' if v else 'FAIL'] for k,v in m['checks'].items()])
b=m['build']; missed=[f"{n} {k} 第 {i+1} 次 {fmt(v)} ms" for n,d in g.items() for k,x in d.items() if k.endswith('Ms') and x['limit'] for i,v in enumerate(x['samples']) if v is not None and v>x['limit']*1.5]
status='停机，本机保留候选及全部证据' if m['status']=='STOP' else '通过'
fail='、'.join(m['blockingFailures']) or '无'
static=(e/'static-gate-utf8.md').read_text('utf-8-sig')
count=Counter(line.split('|')[-2].strip() for line in static.splitlines() if line.endswith('|') and line.split('|')[-2].strip().startswith(('PASS','FAIL','N/A')))
text=f"""# 19.3b-r3 首屏纸本字体复测

**{status}。** 正式构建 SHA-256 为 `{b['distSha256']}`。独立 Edge 冷启动的 FCP 中位数为 NET-A {fmt(g['NET-A']['fcpMs']['median'])}、NET-M {fmt(g['NET-M']['fcpMs']['median'])}、NET-S {fmt(g['NET-S']['fcpMs']['median'])} ms，均超过 r2 的 180、304、496 ms。NET-A 和 NET-M 也超过原 G1 的 200、400 ms。[总指标](metrics.json) · [校验过的本机构建](build.json) · [逐次原始样本](formal/g1-final.json) · [逐请求字体实传](formal/font-requests.json)

## 诊断与修复

对 r2 的六次独立自动分档诊断中，一次自然进入纸本。① 排除 preload / CORS 失配，两条预载各复用一次，同源凭据与实际请求头一致。② 支持纸本首屏载入完整字体表。完整表与多个同 URL 的字形声明导致 57 个字体请求，共 1,065,392 B。③ 排除本次复现中的 6 秒带宽超时因果。GPU 读回 p50 为 49.8 ms，超过原 22 ms 分界，约 568 ms 进入纸本。完整宋体表在约 623 ms 才发出，6000 ms 是 NET-A 采样器的观察期限。[逐假设证据表](diagnosis/README.md) · [r2 网络与状态](diagnosis/auto-cold-1.json) · [r2 纸本浏览器 trace](diagnosis/r2-forced-read.trace.json.gz)

本次为书房纸本生成同源宋体补充切片，沿用首屏已有字形。书房纸本直接使用两个切片，其他需要完整宋体的页面按原入口加载，每个切片 URL 在完整表内合并为一条声明。三份首屏字体与 r2 的 SHA-256 均相同，新增纸本切片为 7,508 B。[字形覆盖、文件散列及声明计数](controls/font-assets.json)

GPU 分档、400 ms 动画、观察器和网络阈值均保持原值。[纸本实传与实际渲染字体](controls/r3-paper-1440.json) · [r3 纸本浏览器 trace](controls/r3-forced-read.trace.json.gz) · [三视口独立纸本对照日志](controls/control.log)

{proof}

## 正式批次

三个档案，各五次。每次新起一个独立 Edge 浏览器进程及冷缓存上下文，原始观察器保留。CDP 在现有网络会话被动记录请求 ID、URL、发起栈、起止时点、传输净荷和含头传输字节。每个字体均逐请求核对 Content-Length 与 Resource Timing，重复请求逐笔计入。请求记录中 `mode` 字段是 referrerPolicy，真实请求模式见 `requestHeaders.Sec-Fetch-Mode`。[正式协议](formal/protocol.md) · [回放程序](replay/official-cold.py) · [采样前保留的单进程批次](shared-process/g1-final.json) · [该批逐请求记录](shared-process/font-requests.json)

{summary}

{fn}

长任务单位为次，原窗口为导航后 3000 ms 内开始且时长超过 50 ms 的任务。NET-S 首帧无原阈值。“—”为原观察器返回空值。超过原时限 150% 的样本为 {', '.join(missed) or '无'}。r2 的 180 / 304 / 496 ms 基线来自同一进程的冷缓存上下文；本次仍按作者指定数值验收。只读阶段 r2 的六个独立进程在 NET-A 的 FCP 为 468、472、456、460、452、464 ms，与正式数据分开，不能用于替换 r2 基线或判定字体修改造成了时间差。单进程批次、独立 trace 与校准批次均单独留存。[五次范围及阈值](formal/g1-final.json) · [逐档字节预算](formal/bytes-final.json)

## 校准和门禁

{calrows}

{gates}

通用门禁计数为 {dict(count)}。保护清单 {m['protected160']}，旧站 {m['routeCounts']['v17']}/14、V18 {m['routeCounts']['v18']}/32。单元测试 {m['tests']['passed']} 项、内容包测试 {m['packTests']['passed']} 项。海报最低文字对比度 {m['contrastMin']:.2f}，最小触控区 {fmt(m['minTouchPx'])} px，横向溢出 {m['overflowX']} px。[校准表](calibration.json) · [G2](g2.json) · [G3/G4](g34.json) · [保护守卫](guard.log) · [通用门禁](static-gate-utf8.md) · [三视口及旧链](browser.json) · [回焦](paper-focus.json) · [无脚本、旋转及淡出](fallback-rotation-fade.json)

## 原资产与同一时段 R1 对照

16 项发布资产（14 张海报、清单和分享图）、场景输入、两套各 14 帧原图均经 SHA-256 校验。两份只读原型及此前证据目录保留原散列。九张并排图从本候选回环与只读 R1 重新捕获。三字族、390 px 入口位置及眉题沿用作者裁定，原 r2 截图器会给候选额外注入完整字体表。本次按真实页面字体截图。对 r2 与 r3 分别用相同截图方法复核，{sum(r['allPixelsEqual'] for r in same.values())}/9 张并排图逐像素相等，左侧候选画面最大平均 RGB 差为 {max(r['candidateMeanAbsoluteRGB'] for r in same.values()):.4f}/255。[同口径像素核对](controls/same-capture-pixels.json)

七个时段在 1440 和 390 上另测对比度，360 做入口及排版回归。[资产散列](verified-hashes.json) · [旧证据清单](diagnosis/baseline-evidence.json) · [逐图校验](comparisons.json) · [对比度](poster-contrast.json) · [390 与 1440 逐帧映射]({link}poster-handoff.json)

{pics}

- [1440 正常淡出逐帧]({link}1440-poster-to-3d-40ms.webp)
- [390 正常淡出逐帧]({link}390-poster-to-3d-40ms.webp)
- [1440 原始逐帧及时间戳]({link}frames/1440/index.json) · [390 原始逐帧及时间戳]({link}frames/390/index.json)
"""
if m['status']=='STOP':text+='\n按作者停机条件，保留本地候选，未创建 r3 快照、提交或推送。\n'
(e/'README.md').write_text(text,'utf8')

