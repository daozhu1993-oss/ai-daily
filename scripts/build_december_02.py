# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-02.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-02.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-02.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-02', 'title': '12 月 2 日 · 工具越快，越要给判断留位置', 'highlights': '九大赛道各四条：Amazon Ergo、DR Tulu 2、ty 1.0、Shopify WebMCP、代理缓存账单、可修改的画布、定格动画视效与编剧的新一轮方法讨论。', 'draft': False, 'epigraph': '人停下来想问题的几分钟，也应该被产品认真对待。', 'lead': '今天的工具又快了一截：Amazon 发布编码与企业代理模型，Astral 把 ty 推到正式版，Shopify 公开让代理直接调用商店工具的经验。另一组原文却把镜头转回了人。Requesty 分析开发者暂停后的缓存重建费用，产品负责人讨论更密集的反馈如何挤满注意力，编剧则在谈创意分歧与情绪经验。对于转型中的产品人，这些信号值得放在同一张桌上：一套流程的效率，要连等待、修改和作决定的时间一起算。对创作者来说也一样，角色规范、工程文件和可以反复商量的空间，都影响最后能交出什么。让机器更快执行的同时，把人需要思考的地方安顿好，省下来的时间才真正属于你。', 'scene': '【虚构工作一幕】代理连发三版方案。产品经理端着咖啡回来：「先停一下。这轮不是缺第四版，是我们还没决定，究竟要替谁解决哪个问题。」'}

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
lines += ['---', '', '### 岛主今日寄语', '', '今天最想留下的一个动作，是在流程里标出“这里需要人想一想”。模型切换前，先拿实际账单和任务测一遍；方案增加前，先把要作的决定说清；镜头生成前，先确认人物在这一场里究竟要什么。停顿不必总被视作低效。有些停顿是在补证据，有些是在照顾合作者，有些是在避免把一条错误的路走得更快。好的工具应当帮助我们分清这些差别。', '', '采编说明：本期于 12 月 2 日采集，优先采用 12 月 1 日以来的一手发布、工程说明、制作访谈及创作文章。实验表现、账单比例、企业规模与平台状态按对应信源时间及口径呈现，未独立复现；付费内容仅依据公开可读部分。传统动画参考不标为 AI 生成，平台上架与下架采用原文最新更新。36 篇原文与 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
