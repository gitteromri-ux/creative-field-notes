from pathlib import Path
from html import escape
from shutil import copyfile
import re

root = Path(__file__).resolve().parent
out = root / 'docs'
(out / 'photos').mkdir(parents=True, exist_ok=True)
rows = re.findall(r'<img src="([^"]+)"[^>]+> \| \*\*(\d+) · (.*?)\*\*<br>(.*?) \|', (root/'README.md').read_text())
cards = []
for src, n, title, direction in rows:
    dest = f'photos/{n}{Path(src).suffix}'
    copyfile(root/src, out/dest)
    cards.append(f'''<article id="photo-{n}" data-n="{n}"><a class="frame" href="{dest}" aria-label="View full photo {n}: {escape(title)}"><img src="{dest}" alt="{escape(title)}"></a><div class="caption"><span>{n}</span><h2>{escape(title)}</h2></div><p>{escape(direction)}</p><label class="pick"><input type="checkbox"> Top 12</label><label class="edit">Edit notes<textarea aria-label="Edit notes for {n}" placeholder="What would you change?" rows="2"></textarea></label></article>''')
template = (root/'gallery-template.html').read_text()
(out/'index.html').write_text(template.replace('<!--CARDS-->','\n'.join(cards)).replace('PHOTO_COUNT',str(len(cards))))
(out/'.nojekyll').touch()
