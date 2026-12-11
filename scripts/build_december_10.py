# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-10.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-10.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-10.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {
    'date': '2026-12-10',
    'title': '12 月 10 日 · 成本和门槛都在下降，算清账才走得远',
    'highlights': '九大赛道各四条：Skild AI 机械臂物理自改进、MiniMax Code 与 Google Anneal 开源、Cloudflare 安全审计 Skill、Railway 48 人撑起裸金属云、Metaview 全员 AI 采用率实践、AI 视频抽卡账与 2026 黑名单编剧复盘。',
    'draft': False,
    'epigraph': '做出第一版越来越便宜，但把账算清、把系统跑稳，一点没变简单。',
    'lead': '今天这批信号，帮我们把 AI 时代的真实成本账摊在了桌面上。有人一个月烧掉一万元 AI 订阅费跑自动循环，效率却没涨上去；半年产出四千多款 AI 小游戏，平台却发现很难赚回 Token 账单；漫剧公司一套片子能赚七八十万，近半利润却可能耗在反复“抽卡”里；哪怕是普通人一晚写完的免费小应用，算上运维、备案和安全防护，上线门槛依然不低。反观跑出来的样本，都在把账算细：MiniMax Code 把成本约束写进运行时，Cloudflare 用百元内美元级开销自动扫漏洞，Railway 仅凭 48 人撑起裸金属云，Metaview 靠拆解一张黑箱表格拉起全员采用率。门槛越低，越要比谁算得清、守得稳。',
    'scene': '【虚构工作一幕】独立开发者关掉通宵空转的代理循环，改先算清 Token 上限、检查数据库权限，再给小工具加上离线导出，这才按下上线按钮。',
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
    '工具把起步门槛拉得很低，很容易让人误以为“做出来”就等于“成了”。今天不妨给手头正在推进的项目拉一张朴素的小账单：算清它的真实 Token 消耗、无效抽卡或返工比例、上线后的维护边界，以及用户到底愿不愿意为最终结果买单。把账算明白，热潮退去之后依然稳稳留在牌桌上。',
    '',
    '采编说明：本期于 12 月 10 日采集，优先采用 12 月 9 日至 10 日的新发布、开源项目、工程博客、行业拆解与主创访谈；企业用户数、Token 成本、小应用上线预算、漫剧抽卡成本与 API 市场报价均按对应信源口径，未独立复现；传统电影特效造型、定格短片与二维喜剧动画参考均已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。',
    '',
]

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
