# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-05.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-05.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-05.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-05', 'title': '12 月 5 日 · 给省下来的时间一个去处', 'highlights': '九大赛道各四条：本地 Comfy Agent、端侧机器人模型、编程代理账单、多语言语音评测、轻阅读入口、混合动画管线与微预算电影经验。', 'draft': False, 'epigraph': '效率的收益，应该回到使用工具的人身上。', 'lead': '今天的新工具，已经能替人完成不少具体动作：Comfy Agent 在本地搭节点，录屏软件留下操作日志，紧凑模型努力把机器人计算搬回设备。OpenRouter 的报告则把成本拉开来比较，让人看见模型选择怎样改变账单。但省得更多之后，还要决定把余量用到哪里。Readling 把阅读缩成主屏上一百字，动画主创把新技术用来寻找过去难以实现的画面，另一篇数据叙事追问生产率为什么没有总变成更短的工时。对转型中的产品人和独立创作者，这些信号连着同一笔账：工具减少了哪些负担，我们又把什么重新放回了日程？留给作品的耐心、留给用户的理解，以及一段完整的休息，都值得成为提效后的明确安排。', 'scene': '【虚构工作一幕】代理把四小时的整理提前做完。日历弹出三项新任务，创作者没有立刻点接受。他先留出半小时，翻开那本总想读、总没开始的书。'}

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
lines += ['---', '', '### 岛主今日寄语', '', '今天可以给省下来的时间起个名字：用来把一个镜头磨得更准确，用来听完一次用户反馈，用来把一本书真正读进去，或者用来准时结束工作。给它一个位置，比把任务表继续填满更需要主动。工具的改进可以带来更多可能，怎样使用这些可能，仍由我们安排。对独立创作者来说，能长期保持观察与创作的状态，也是值得认真经营的资产。', '', '采编说明：本期于 12 月 5 日采集，优先采用 12 月 4 日以来的新发布、工程报告和制作访谈，并补充本周多语言评测。历史案例回看、既有工具的新收录与旧编剧方法文均明确性质。成本、性能、用户规模与个人经验按对应信源口径，未独立复现；会员内容仅依据公开部分，付费推广访谈注明性质。传统动画参考不标为 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
