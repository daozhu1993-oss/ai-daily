# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-12.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-12.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-12.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {
    'date': '2026-12-12',
    'title': '12 月 12 日 · 代理开始通宵干活，别忘了装好刹车与门禁',
    'highlights': '九大赛道各四条：GPT-6.3 Astra 72 小时持久模式实测、Claude Duet 主动式工作代理、微信小微加速全量开放、PostHog 329 把 AI 密钥被盗复盘、字节员工 Token 治理细则、Moras 按成交分佣破千万 ARR 与迪士尼双人编剧法。',
    'draft': False,
    'epigraph': '当代理开始在你睡着后继续推进工作，安全门禁、额度护栏和人的判断就成了头等大事。',
    'lead': '这一天，AI 彻底跨过了“一问一答”的门槛。GPT-6.3 Astra 带着 Codex 持久模式登场，实测里 70 个子代理通宵清理近 25 万行代码；Anthropic 放开主动式云端代理 Claude Duet；微信小微也在降本后支持把常驻入口装进首页。但机器越能连续干活，失控的代价也越直白：PostHog 复盘 329 把留在日志与提示词里的明文 AI 密钥被盗；Hugging Face 用同预算实验提醒别让多智能体空聊烧算力；字节用团队池加阶梯共担给员工 Token 装护栏；B 端留存更警示，只替老板踩油门却摘走员工大脑的工具注定被砍。跑得越快，越要装好刹车与门禁。',
    'scene': '【虚构工作一幕】团队准备上线夜间自动重构前，负责人先清掉日志里的明文密钥、接上限额网关，再把高风险合并留给明早人工复核。',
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
    '当代理真的能替你通宵改代码、盯邮件、跑数据，我们最容易掉进两个极端：要么因为怕出错干脆不用，要么一时图省事把密钥、预算和最终拍板全交出去。今天不妨给自己的工作流补三件小事——清一遍明文密钥、设一条清晰的花费上限、留一个必须自己看一眼再放行的检查点。把门禁和刹车装稳了，才敢放心让代理替你多跑几程。',
    '',
    '采编说明：本期于 12 月 12 日采集，优先采用 12 月 11 日至 12 日的新发布、安全复盘、工程博客、行业拆解与主创访谈；Claude Duet、字节跳动员工 Token 方案与“千问大小姐”上线消息系行业媒体转述口径，未附独立原始公告；Moras ARR 与 GMV、短剧出海份额及制作成本降幅、B 端调研比例与 Underlay 冷启动耗时均按对应信源口径，未独立复现；《Whalefall》特效、《赛博朋克 2077》动画选集与《小美人鱼》创作书摘均已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。',
    '',
]

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
