# coding: utf-8
"""Generate 2026-12-15 issue only from verified candidate snapshot; then append dedup URLs."""
from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parents[1]
EDITORIAL_PATH = Path(sys.argv[1])
data = ROOT / 'scripts/candidates-2026-12-15.json'
used_path = ROOT / 'scripts/all-used-urls.json'
report = json.loads((ROOT / 'scripts/verification-2026-12-15.json').read_text())

assert report['passed'] and len(report['endpoints']) == 72 and all(x['ok'] for x in report['endpoints'])
assert hashlib.sha256(data.read_bytes()).hexdigest() == report['candidate_sha256']
assert hashlib.sha256(used_path.read_bytes()).hexdigest() == report['used_sha256'], 'Dedup database changed: verify again before generation.'

rows = json.loads(data.read_text())
ed = json.loads(EDITORIAL_PATH.read_text())
out = ROOT / 'src/content/daily/2026-12-15.md'
assert not out.exists(), 'Issue exists; inspect before overwriting.'

meta = {
    'date': ed['date'],
    'title': ed['title'],
    'highlights': ed['highlights'],
    'draft': ed['draft'],
    'epigraph': ed['epigraph'],
    'lead': ed['lead'],
    'scene': ed['scene'],
    'cover': rows[0]['media'],
    'items': rows,
}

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
    ed['closing'],
    '',
    ed['editorial_note'],
    '',
]

out.write_text('\n'.join(lines))
used = json.loads(used_path.read_text())
new = used + [x['url'] for x in rows]
assert len(set(new)) - len(set(used)) == 36
used_path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + '\n')
print('Wrote', out, '; dedup', len(used), '->', len(new))
