# coding: utf-8
"""Generate only from the verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / 'scripts/candidates-2026-12-14.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-14.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
out = ROOT / 'src/content/daily/2026-12-14.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {
    'date': '2026-12-14',
    'title': '12 月 14 日 · 拼完模型新鲜劲，真正难啃的是交付、流水与硬骨头',
    'highlights': '九大赛道各四条：豆包手机助手下线系统级智能体、MiniMax 接入 DeepSeek Flash 协同降本 72%、Jeff Patton 谈 AI 未改产品基本功、3700 个独立项目真实流水、5 家巨头 AI 交付账与 Seedance 新版官宣。',
    'draft': False,
    'epigraph': '模型能力越来越便宜，难啃的从来是权限边界、业务上下文和愿意掏钱的窄场景。',
    'lead': '周一这批一线信号，把行业从“追新模型”拉回了“啃硬骨头”。豆包手机助手在今晚下线两款机型的系统级图形界面智能体，提醒跨应用自动化绕不开权限与生态博弈；MiniMax 放下门户之见在自家套餐接入自部署 DeepSeek Flash，靠基建与高低搭配把成本打下 72%。产品与商业侧同样清醒：Jeff Patton 直言 AI 只会让团队更快做蠢事；微软给自家销售配 Copilot 照样掉活跃，倒逼五大巨头都转向重人力的流程交付；追踪 3,700 个出海独立项目的流水更戳破幻想——开发工具最难赚，真正稳收大钱的都在替传统行业啃脏活。',
    'scene': '【虚构工作一幕】产品经理合上新模型跑分表，跟着一线销售跑了半天客户，把三个口头例外写进系统规则，试点续费率这才止跌。',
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
    '新模型每周都在发，但真正能留住用户和利润的，往往是那些听起来一点也不性感的苦活：把业务里的口头例外写进上下文、帮传统行业修好一个导出吞零的细节、在演示之外死磕交付和留存。新的一周刚开始，不妨挑一块大家都在绕着走的硬骨头先啃下去。',
    '',
    '采编说明：本期于 12 月 14 日采集，优先采用 12 月 12 日至 14 日的官方公告、行业实测、工程复盘与主创访谈；豆包手机助手公告、MiniMax M Plan 降本口径、Anthropic 用户调研、AI 论文筛查及 Seedance 新版本传闻源自行业媒体报道，其中 Seedance 版本号与 45 秒/70 素材参数尚属第三方爆料口径；Jeff Patton 访谈为付费内容，仅据公开导读与大纲整理；3,700 余个海外独立项目流水属 V2EX 社区长期观测口径；RSCode 性能与 Yalla 游戏流水均按对应信源口径，未独立复现；PdfCraft 已注明处于 Early alpha，奥斯卡季独立动画短片精选已注明并非 AI 生成。36 篇原文与 36 张配图另经真实 GET 全量校验。',
    '',
]

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
