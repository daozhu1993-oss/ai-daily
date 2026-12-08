# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-08.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-08.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-08.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {'date': '2026-12-08', 'title': '12 月 8 日 · 别让大模型一把梭，拆成步骤才可控', 'highlights': '九大赛道各四条：GitHub Copilot Fusion 按步降本、DeepMind 用 Lean 编译器核查两万篇论文、Anthropic 4 步 AI 编辑流、阿里 HappyWan 45 秒视频实测、腾讯 DramaBuddy 与纽约时报收购 Letterboxd。', 'draft': False, 'epigraph': '把任务拆成可核验的每一步，速度和质量才不会互相拆台。', 'lead': '今天的几条重磅发布，共同打破了“丢一句提示词让模型一把梭”的幻想。GitHub Copilot Fusion 把编程拆成每一轮单独选模型，成本压到约三分之一；DeepMind 把两万篇论文转写成 Lean 代码交给编译器硬核验，挑出 829 篇反例；Anthropic 工程负责人直言别让 AI 代笔，先当编辑聊透观点；Kerf 则在构建期直接拦截跑偏的 AI 界面样式。视频与内容端同样如此：阿里 HappyWan 给出 70 个参考槽与时间戳局部改道具，抖音把互动拆成卡面热身与落地页。对转型中的产品人和独立创作者，真正的掌控力来自拆步骤、设检查点，而不是祈祷一次抽卡成功。', 'scene': '【虚构工作一幕】团队停掉“一句话生成整站”的脚本，改成先过观点提问、再跑设计校验、最后局部修镜头。返工减少了一半，成片终于像自己做的。'}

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
lines += ['---', '', '### 岛主今日寄语', '', '今天不妨挑一条最常让你反复返工的 AI 流程，把它拆成两到三个有明确检查点的步骤：写稿前先让模型挑错不准动笔，写界面前先挂上构建校验，做视频前先备齐参考与局部修改边界。模型越强，拆解问题和定义验收的人反而越值钱。稳稳把每一步接住，作品才会长出真正属于你的辨识度。', '', '采编说明：本期于 12 月 8 日采集，优先采用 12 月 7 日至 8 日的新发布、官方公告、产品实测与创作者专访；剧本精读法第七篇为近期阅读指南重新引用的旧方法文，产品经理读书指南为五周年连载收官章，Atlassian 访谈已注明赞助语境。榜单成绩、降本比例、检测识别量与单家媒体实测表现均按对应信源口径，未独立复现；传统三维动画长片参考已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。', '']

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
