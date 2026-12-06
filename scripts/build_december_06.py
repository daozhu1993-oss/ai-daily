# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-06.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-06.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-06.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-06', 'title': '12 月 6 日 · 把壳做薄，把重心放回真实问题', 'highlights': '九大赛道各四条：Anthropic 与 OpenAI 加密联署、微软极简代理 Freehand、AI 真实创业 77 小时评测、苹果年度 App 榜单、音乐报告“AI 味”复盘、语音精修与单场景编剧法。', 'draft': False, 'epigraph': '工具越聪明，多余的包装越容易成为束缚。', 'lead': '今天的几条重要信号，都在指向同一件事：减少多余的层层包装，回到问题本身。微软 Freehand 把代理外壳削成命令行、记忆和计量表，在自家评测中跑赢了规则繁复的原厂套壳；MMM-Bench 让三款前沿模型拿真钱创业 77 小时却无一盈利，说明离真实商业闭环还差着获客与信任。回到产品现场，苹果年度榜单把掌声留给了手感扎实的应用，音乐年度报告因为“AI 味”太重反而失去共鸣，庞伯特发球机放弃全能机器人后却凭回位喂球打通了市场。对转型中的产品人和独立创作者，少包一层看似聪明的壳，多盯住真实场景里的手感、边界和交付，路才会走稳。', 'scene': '【虚构工作一幕】独立开发者删掉三百行限制 Agent 的繁琐脚本，只留命令权限与费用上限。页面精简一半后，测试用户反而第一次顺利完成了下单。'}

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
lines += ['---', '', '### 岛主今日寄语', '', '今天不妨给手头的项目做一次减法：删掉一层为了显得“很智能”却增加理解成本的包装，把控制权、反馈手感和真实边界交还给使用它的人。无论是写一个开源小工具、打磨一段短片配音，还是推进一场单场景戏的冲突，克制往往比堆砌更有力量。把壳做薄之后，真正重要的东西才会被看见。', '', '采编说明：本期于 12 月 6 日采集，优先采用 12 月 3 日至 6 日的新发布、实测与访谈；工业剧本单场景指南为会员电子书页面，仅据公开导读与节选整理，剧本精读法第三篇为近期阅读指南重新引用的旧方法文，产品度量读书指南为五周年连载章节。评测得分、众筹金额、投放报价与单次产品实测均按对应信源口径，未独立复现；传统电影视效、实拍摄影与独立动画参考均已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
