# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-03.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-03.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-03.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-03', 'title': '12 月 3 日 · 能执行之后，还要知道为何而做', 'highlights': '九大赛道各四条：Gemini 实时语音、MolmoWeb 2、CellGemma、多人代理权限、检索与缓存实测、互动镜头手册、Niji 插画实测和观众参与叙事。', 'draft': False, 'epigraph': '把事情做完，是能力；知道它为什么值得做，是方向。', 'lead': '今天的新发布把执行推得更远了：语音模型更及时地回应，网页代理学习长程操作，常驻代理开始监听邮件与设备变化。随之浮上来的问题也更具体：多人画布里，一位用户的授权能不能被另一位借走？转写正确的大多数词，能不能补回一个错误的账号？工具越能动手，产品人越需要把这些细处想清楚。另一边，Ryo 在谈软件留下的思想，编剧在谈观众为什么愿意跟随人物，镜头手册则从情绪反推机位。对于转型中的产品人和独立创作者，这几件事其实挨得很近：先知道希望改变谁的处境，再安排机器做哪一步，最后留下能检查、能修正的结果。执行范围扩大时，也给目的、边界和人的感受留一个明确的位置。', 'scene': '【虚构工作一幕】代理问：「这四个版本都能上线，选哪个？」产品经理把鼠标移开：「先说清楚，用户打开它的第一分钟，我们希望帮他少烦恼哪件事？」'}

meta['cover'] = rows[0]['media']
meta['items'] = rows

lines = ['---']
for k, v in meta.items():
    if k != 'items':
        lines.append(k + ': ' + json.dumps(v, ensure_ascii=False))
    else:
        lines.append('items:')
        for x in v:
            for j, (key, val) in enumerate(x.items()):
                lines.append(('  - ' if j == 0 else '    ') + key + ': ' + json.dumps(val, ensure_ascii=False))
lines += ['---', '', '### 岛主今日寄语', '', '给自己留一个比功能清单更短的问题：这个东西，希望让谁的哪一刻变好？把答案放在桌上，再看今天的模型、代理、字体、镜头和分发入口，就容易分清哪些值得试，哪些可以先放下。执行越来越容易，选择反而更需要耐心。做完以后，也别急着只看产出量：用户是否少等了一次，协作者是否少猜了一步，故事里的人是否更可信，这些都是值得留下的进展。', '', '采编说明：本期于 12 月 3 日采集，优先采用 12 月 2 日以来的新发布、工程文章、制作访谈与创作分析；较早的访谈、新收录工具和原型明确按自身性质呈现。性能、收入、成本与实验结果按对应作者口径，未独立复现。动态页面已另行打开核读；会员内容只依据公开部分，视频短讯只采用可核实的公开说明。传统视效案例不标为 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
