# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-09.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-09.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-09.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-09', 'title': '12 月 9 日 · 代理接管流量之后，人来守住标准与质感', 'highlights': '九大赛道各四条：DeepMind Nano Banana 3 图层控图、OpenRouter 3.1 千万亿 Token 年度账本、Claude Code 给模型松绑、Shopify 90 天 Rust 重写、Gemini Notebook 多格漫画、微短剧四档新规与 2026 剧本黑名单。', 'draft': False, 'epigraph': '机器已经跑成了流量主力，人的价值留在定义标准与打磨质感。', 'lead': 'OpenRouter 2026 报告给出转折数字：平台周流量飙至 250 万亿 Token，自主代理已占 79%。同一天，Shopify 公开黑五前用代理舰队重写 Rust 引擎的实录，Claude Code 团队也提醒给模型“松绑”，拆掉过时脚手架。创作端同样走向可控：Nano Banana 3 引入可编辑图层，Gemini Notebook 上线多格漫画，苹果将实验性交互视频延迟压到 14 毫秒。但产能越充沛，标准越分高下——广电将微短剧分四档断供换皮量产，tldraw 讨论软件退回高信任小房间。把执行交给代理后，守住测试规范、审美质感与真实口碑，才是人的护城河。', 'scene': '【虚构工作一幕】代理一夜跑通了两百条接口用例。天亮后，主创没有直接发版，而是花一小时删掉冗余提示词、调准封面图层，再把成品发进熟人小群。'}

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
lines += ['---', '', '### 岛主今日寄语', '', '当代理承担了近八成的调用量，工作里真正稀缺的早已不是“再多生成几版”，而是谁能写出一套让代理对得齐的行为规范，谁能替产品守住那一点不肯将就的质感。今天不妨清一清手头沿用半年的旧提示词，顺手把最关键的一条验收标准写清楚。把重复动作交给机器，把判断和体面留给自己。', '', '采编说明：本期于 12 月 9 日采集，优先采用 12 月 8 日至 9 日的新发布、官方工程博客、行业报告、政策解读与主创访谈；Lenny 管理专栏为付费长文，仅据公开导读整理；Gemini Notebook 多格漫画报道源自行业媒体转述官方公告。平台 Token 流量、产品 MRR、测试延迟与单次购票实测均按对应信源口径，未独立复现；苹果 FastFrames 已注明属实验研究模型，传统二维独立动画参考已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
