# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-11-29.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-11-29.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-11-29.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-11-29', 'title': '11 月 29 日 · 生成之后，谁来验收', 'highlights': '九大赛道各四条：MiniMax 软件逆向实验、程序绘图成本、本地推理、混元 3D 资产流程，以及动画表演、编剧选题与产品评测的真实取舍。', 'draft': False, 'epigraph': 'AI 能帮你多做十份，不能替你决定哪一份值得交出去。', 'lead': '今天最值得看的，是生成之后的那些细节。MiniMax 披露模型复刻闭源软件的内部实验，Koppar 把 AI 辅助设计的电路板焊出来，也公开了返工记录；一幅程序画按 API 标价折算要七百多美元，真正推动它变好的，却是一轮轮具体反馈。再看混元 3D，从模型到拆件、低模和 UV，每一步都提醒人：能生成与能交付之间，还有不少活。工具正在压低尝试的门槛，验收却不能一并省掉。产品人需要知道答案是否有用，创作者需要知道角色是否动人，经营者需要知道下一单是否还得堆人。今天这期就沿着这些问题看：哪里可以放心交给机器，哪里还需要你看懂、试过，并为结果负责。', 'scene': '【虚构工作一幕】代理交来十版海报。产品经理把窗口缩到手机大小：「先别继续画。标题能读清吗？明天换日期，要重做多久？」'}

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
lines += ['---', '', '### 岛主今日寄语', '', '今天这些案例，反复让我想到一件小事：验收标准最好写在开工之前。做图，就先说清文字能不能改；做模型，就先跑通一件资产的拓扑、贴图和复用；做 Agent，就先拿几道真实问题，看它能否帮人把事办成。你越清楚自己准备交付什么，机器的速度才越有用。也给自己留一点拒绝的自由：十个方案里没有一个合适，可以停下来重想问题，而不是再生一百个。', '', '采编说明：本期于 11 月 29 日采集，结合当日动态、近期产品页面与 11 月 24—28 日发布的制作访谈及方法文章；个别教程和既有作品明确标注其性质。性能、实验结果与成本按作者公开口径转述，未独立复现；可访问的付费文章仅依据公开部分。动画制作参考明确区分传统管线与 AI 工具。外链及配图另以真实 GET 请求全量验证。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
