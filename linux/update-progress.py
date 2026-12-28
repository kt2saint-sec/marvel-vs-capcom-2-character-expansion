"""Edit progress.json after an in-game check, then run python3 linux/update-progress.py."""
import html
import json
from pathlib import Path
here = Path(__file__).resolve().parent
root = here.parent
data = json.loads((here / 'progress.json').read_text())
revision = html.escape(data['revision'])
bars = []
height = 27 + 51*len(data['milestones'])
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img" aria-labelledby="title">',
       '<title id="title">MVC2 Ultimate port progress</title>',
       f'<rect width="900" height="{height}" rx="13" fill="#101835"/>',
       '<g font-family="Arial, sans-serif" font-size="19" font-weight="bold" fill="white">']
for i, (name, n, total, evidence) in enumerate(data['milestones']):
    assert 0 <= n <= total and total > 0
    label, note = html.escape(name), html.escape(evidence)
    y = 36 + i*51
    fill = '#6be3ff' if n==total else '#ffe137'
    svg += [f'<text x="24" y="{y+7}">{label}</text>',
            f'<rect x="327" y="{y-7}" width="438" height="15" rx="7" fill="#344062"/>',
            f'<rect x="327" y="{y-7}" width="{438*n/total:.2f}" height="15" rx="7" fill="{fill}"/>',
            f'<text x="873" y="{y+7}" text-anchor="end" fill="{fill}">{n} / {total}</text>']
    state = 'complete' if n == total else 'partial'
    bars.append(f'<div class="milestone {state}"><label for="port-{i}">{label}</label><strong>{n} / {total}</strong>'
                f'<progress id="port-{i}" value="{n}" max="{total}">{n} of {total}</progress><p>{note}</p></div>')
svg.append('</g></svg>')
(here / 'progress.svg').write_text('\n'.join(svg)+'\n')
p=root / 'index.html'
start, end = '<!-- port-start -->', '<!-- port-end -->'
s=p.read_text()
assert s.count(start)==s.count(end)==1
p.write_text(s[:s.index(start)+len(start)]+f'\n<p class="kicker">Linux checks through {revision}</p>\n'+'\n'.join(bars)+'\n'+s[s.index(end):])
