# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-07.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-07.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-07.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-07', 'title': '12 月 7 日 · 会生成之后，比的是谁接得住真实交付', 'highlights': '九大赛道各四条：OpenUI 生成式界面标准、YouTube 停发纯 AI 音乐订阅分成、氛围编程平台 Anything 关停、AI 界面坏味道清单、前线部署工程师暴涨、Anamana AI 短剧成本账与《异形》主题写法。', 'draft': False, 'epigraph': '生成只是起跑线，能过评审、进流程、担责任才算交付。', 'lead': '今天从大厂到独立团队的信号，都在把注意力从“能不能生成”拉回“能不能交付”。估值一亿美元的氛围编程平台 Anything 宣布关停，YouTube 将纯 AI 音乐移出订阅分成池；另一边，出海 AI 短剧虽把单剧算力成本压到三千美元以内，但多平台热榜仍由实拍主导，小微经营者把 AI 真正装进流程的比例也仅约 6%。与此同时，真正往前走的团队正在补齐交付链条：OpenUI 把回答变成原生组件，Plannotator 按风险排队审代码，前线部署工程师招聘一年暴涨四倍。对转型中的产品人和独立创作者，与其继续比谁生成得更快，不如把功夫花在评审标准、安全护栏和真实场景的最后一公里。', 'scene': '【虚构工作一幕】代理十分钟生成了完整页面。开发者没有立刻上线，而是对照清单删掉多余光晕、补上回滚边界，才按下发布键。'}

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
lines += ['---', '', '### 岛主今日寄语', '', '生成门槛拉平之后，平庸的产出反而更容易淹没真正的好东西。今天不妨挑一项手头正在用 AI 加速的工作，替它补上一道明确的交付门槛：一份风险评审规则、一个防撞边界、一次离线可迁移导出，或者删掉两处只为好看却帮不到用户的装饰。把交付接稳，工具省出来的速度才真正属于你。', '', '采编说明：本期于 12 月 7 日采集，优先采用 12 月 5 日至 7 日的新发布、政策变动、实测与访谈；《异形》主题拆解为会员电子书页面，仅据公开导读与节选整理，剧本精读法第四篇为近期阅读指南引用的旧方法文，Lenny 播客按公开节目导读整理。平台流水、单剧算力成本、调研比例与单机实测均按对应信源口径，未独立复现；传统三维视效电影与二维动画参考均已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
