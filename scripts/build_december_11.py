# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-11.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-11.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-11.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {
    'date': '2026-12-11',
    'title': '12 月 11 日 · 别只盯着模型跑分，真正决定成败的是落点与入口',
    'highlights': '九大赛道各四条：Gemini Transcribe 1 与开源扩散编程模型 ZAYA1.5、tldraw 白板 MCP 巧借本机浏览器、Cloudflare 4000 万代理仓库、Excel Copilot 跑分与用量反差、开源导演 Skill 审分镜与冲奥单场景短片拆解。',
    'draft': False,
    'epigraph': '模型能力越来越接近，真正拉开身位的，是你把能力嵌进哪一步工作流。',
    'lead': '今天多条一线实录，都在打破“谁跑分高谁赢”的幻觉。微软 Office 负责人复盘 Excel Copilot 时直言，上线初期评测跑分落后，但凭借工作流原生入口，真实用量反而远超竞品；美国信用社选企业 AI 宁要“八成质量但在现有合规环境里”的方案；做软件的人也开始反思，高频任务并不需要再硬塞一个聊天框。工程与创作端同样在找更稳的落点：tldraw 放弃云端无头浏览器，改借用户本机标签页打通白板 MCP；Cloudflare 为代理把 Git 改造成四千万个随建随毁的小仓；漫剧作者干脆把审片标准做成导演 Skill 卡在生成之前。比起空卷参数，选准入口和约束更能决胜。',
    'scene': '【虚构工作一幕】产品经理删掉界面右下角无人点开的悬浮聊天框，把 AI 审校直接嵌进提交按钮旁，当周团队真实调用率翻了两倍。',
}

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
lines += [
    '---',
    '',
    '### 岛主今日寄语',
    '',
    '这两年我们看了太多榜单冠军，却也见过不少跑分惊艳、打开三次就吃灰的工具。决定一个 AI 产品或内容能不能活下来的，往往不是多出的那几个百分点，而是它有没有自然长在用户原本的动作里——少一次切换、少一遍解释、提前拦住一次低级返工。今天不妨检查一下自己手头的项目：我们是在给旧流程硬贴 AI 补丁，还是真的找准了那个非它不可的落点？',
    '',
    '采编说明：本期于 12 月 11 日采集，优先采用 12 月 10 日至 11 日的新发布、官方工程博客、行业拆解与主创访谈；Qwen-SVG 仓库当前公开技术报告与 SVG/音视频样例，尚未放出权重与推理代码；ZAYA1.5-8B 跑分、CLIFF 与 EpNova 下载收入、即梦导演 Skill 秒级单价及元宝搜索广告频率均按对应信源口径，未独立复现；真人版《海洋奇缘》特效参考与 Adult Swim 短片《Scribes》均已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。',
    '',
]

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
