# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-01.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-01.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-01.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-01', 'title': '12 月 1 日 · 开放之后，真正能带走什么', 'highlights': '九大赛道各四条：Ai2 小模型全流程开放、Mistral 多模态检索、IBM 文档转换、NVIDIA 失败分析、视频声音分轨、可修改工程与新一轮编剧精读。', 'draft': False, 'epigraph': '模型、素材、工程文件和许可，才是一套工具真正交到你手里的东西。', 'lead': '今天的开放消息很密集：Mistral 交出多模态检索模型，Ai2 连小模型的训练数据与中间检查点一起公开，IBM 继续把文档里的表格和阅读顺序留下来。每多拿到一层材料，开发者就多一层理解和修改的空间。要看的细项也更多了：代码现在能否下载，模型是基础版还是对话版，项目能否继续编辑，许可究竟覆盖什么。LiorUI 的仓库就提醒人留意计划开源与代码已经可得的差别。对于转型中的产品人和创作者，这些小字会影响后来的大事：换工具要重做多少，换模型有没有参照，交付后还能不能修。把试用、定制与迁移这笔账提前算清，开放的资源才会逐渐变成自己的能力。', 'scene': '【虚构工作一幕】演示片播放完，制作人没有点生成。他打开交付清单：「模型能换吗？字幕在哪改？半年后再做第二集，这套工程还能接着用吗？」'}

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
lines += ['---', '', '### 岛主今日寄语', '', '挑工具时，可以多要一份交付清单：哪些模型能下载，哪些素材能商用，哪些文件能继续改，哪些步骤还需要手工补。对一人公司来说，最难受的往往是做完才发现带不走；对创作者来说，是想改一处细节却只能整段重来。今天这些开放资源值得试，也值得慢一点看清说明。先用自己的小项目跑完一轮，把过程与结果留住，下一次才不会重新从零解释、从零试错。', '', '采编说明：本期于 12 月 1 日采集，优先采用 11 月 30 日以来的一手发布、工具页面与创作文章。历史设计的新收录、既有写作系列的汇总、读书指南和个人实测均明确标注性质；性能、费用及规模按作者公开口径，未独立复现。涉及开放范围与授权以项目说明为准，36 篇原文和 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
