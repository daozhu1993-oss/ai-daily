# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-04.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-04.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-04.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-04', 'title': '12 月 4 日 · 完成之后，再问一句', 'highlights': '九大赛道各四条：MiniMax M4 技术报告、Molmo 3、Qwen4、团队文档与本地画布、设计系统绑定、邮件投递链路、AI 镜头控制与第二幕修改。', 'draft': False, 'epigraph': '“完成”是一个状态，能否接着用，才是一次交付。', 'lead': '今天有几篇原文，很适合在看完演示之后再读一遍。MiniMax M4 公布了技术报告，权重仍待发布；Figma 提醒我们，两个按钮看起来一样，背后的变量绑定可能早已不同；Resend 则把邮件接口返回成功之后的队列、重试与投递重新拆开。它们把“完成”推回了具体的使用现场。对于转型中的产品人和独立开发者，真正需要接住的是后半程：模型能不能部署，设计还能不能统一修改，用户是否真的收到消息。创作也是如此，一张漂亮图、一段流畅视频之后，还有角色连续性、镜头修改和人物选择要处理。今天不妨给自己的交付多留一句追问：下一位接手的人，能靠它继续把事情做下去吗？', 'scene': '【虚构工作一幕】代理报来三个绿色对勾。设计师改了主题，按钮没变；运营打开邮箱，没有新信。产品经理拉开清单：「把成功之后的那一步，也写上。」'}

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
lines += ['---', '', '### 岛主今日寄语', '', '今天可以做一次很小的交付演练：把工具交给明天的自己，看还需要补哪句说明、哪份文件、哪条反馈。设计稿改一次主题，邮件查一次最终状态，角色图试着修一次表情，剧本中段问一次这个选择会带来什么后果。许多问题不会在第一张截图里出现，却会在第二次使用时决定信任。把这些地方照顾好，模型与工具新增的能力，才会一点点长进自己的工作里。', '', '采编说明：本期于 12 月 4 日采集，优先采用 12 月 3 日以来的发布、工程文章与创作内容，并补充近期视频工具比较和制作访谈。既有项目的新收录、历史经验重刊与个人体验均明确性质；MiniMax M4 权重尚待开放。实验成绩与性能数字按对应信源口径，未独立复现；会员资料仅依据公开部分。传统视效参考不标为 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
