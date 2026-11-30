# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-11-30.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-11-30.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-11-30.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-11-30', 'title': '11 月 30 日 · 少搬一次资料，才算多一分智能', 'highlights': '九大赛道各四条：Vitrine 参考画板、多语种语音检索、本地音频与 PDF 工具、WorkRally 剧集流水线、横竖屏动画分发，以及短剧叙事与 Personal Agent 的体验边界。', 'draft': False, 'epigraph': '最省事的工具，是让人少搬一次资料、少解释一遍自己。', 'lead': '工具越来越多，用户却没有多长出两只手。今天看到的 Vitrine，把参考图交到编程代理眼前；Audio Studio 和 PDF Bop，让文件留在浏览器；WorkRally 的实测，则沿着剧本、资产、片段和剪辑往下走。这些产品关心的，是过去被界面切开的同一件事。另一边，小豆的体验也提醒我们：连接器覆盖之外，再聪明的对话仍会卡在登录页和过期链接。对于转型中的产品人，机会可能藏在这里：找到一段让用户反复搬资料、重说要求的流程，把它真正接起来。创作者也一样，分镜、资产和横竖屏分发最好提前想好。少添一个孤立按钮，多照顾一次交接，才更接近用户愿意留下来的理由。', 'scene': '【虚构工作一幕】设计师把参考图又贴了一遍。产品经理问：「上个工具不是存过吗？」她指着三个窗口：「它们都记得，只有彼此不知道。」'}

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
lines += ['---', '', '### 岛主今日寄语', '', '今天选工具，我想多问一句：用完之后，谁来接下一步？给编程代理的参考图、交给施工方的房间简报、准备横竖屏发行的动画，都需要有人在不同环节之间把意思传完整。一人公司尤其经不起这些小损耗：每次重传、重说、重改看着只花几分钟，积起来就是一天。先别急着把工具箱塞满，挑一段最常断开的流程，把输入、修改和交付接好。省下来的精力，才有机会用在故事、判断和与用户的交流上。', '', '采编说明：本期于 11 月 30 日采集，结合当日科技与产品动态、近期研究说明和创作方法文章。工具能力、实验数字与运营数据均按原作者公开口径呈现，未独立复现；新收录的历史设计作品与传统动画参考均在条目中说明。原文中不能对应一手说明的模型规格、仅返回验证页的候选未采用。36 篇原文和 36 张配图另以真实 GET 请求全量检测。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
