# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-13.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-13.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-13.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {
    'date': '2026-12-13',
    'title': '12 月 13 日 · 套壳软件越来越便宜，把底座和物理体验做厚才有壁垒',
    'highlights': '九大赛道各四条：GitHub Copilot 轻量化决策模型、快递 100 拆出 CLI/Skill/MCP 物流底座、767 家 YC 公司硬科技占比飙至 35%、No Slop UI 治 AI 味界面、6,000 元实测四大 AI 视频模型与 Hyper3D 智能绑骨。',
    'draft': False,
    'epigraph': '一个周末就能抄出的薄软件正在贬值，深埋进底座接口与真实物理体验的东西才留得下来。',
    'lead': '767 家 YC 新公司的切片很说明风向：硬件、机器人与能源芯片占比跳涨到 35%，传统软件与开发工具收缩，因为编程代理已把浅层软件的复制成本打穿。活得稳的产品都在往两头做厚——一头往底层接口沉，快递 100 放弃硬贴聊天框，把物流能力封成 CLI、Skill 和 MCP 供外部 AI 调用；GitHub Copilot 拆出轻量化决策模型省掉路由空烧；Aakash 扒开月账单发现 87% 的费用耗在缓存读写。另一头往真实手感长，旧 Kindle 改桌面看板、前飞书 CMO 押注 365 美元实体占卜球、Hyper3D 打通可用绑骨。少做薄壳，把底座和体感做厚。',
    'scene': '【虚构工作一幕】产品团队撤掉没人点开的悬浮问答框，把核心查询能力封装成标准 MCP 与 Skill，当天就被合作伙伴的代理接进了主流程。',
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
    '当一个周末就能用代码代理攒出一个像模像样的界面，“做出来”本身就已经不再是壁垒。今天不妨把自己手头的产品或内容放到显微镜下问两句：如果对手明天抄走我的界面，我手里还剩下哪些抄不走的底层接口、真实数据或让人舍不得放下的物理与情感体验？把力气花在看不见的底座和摸得着的质感上，时间才会站在你这边。',
    '',
    '采编说明：本期于 12 月 13 日采集，优先采用 12 月 11 日至 13 日的新发布、一线复盘、行业实测与主创访谈；AlphaFold Kinome、Chrome Gemini 技能更新、英伟达服务器租赁提议与 Anthropic Model4 测试警示均源自行业媒体转述口径，未附独立原始公告；YC 767 家公司统计、6,000 元四大视频模型单轮横评、Aakash 月度 Claude Code 账单拆分与 Ora-Orb 融资信息均按对应信源口径，未独立复现；《哥斯拉-0》视效拆解与独立动画长片《In Waves》均已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。',
    '',
]

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
