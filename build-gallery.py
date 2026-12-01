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
def section(id,title,description,zipfile,items):
    plates=[]
    for n,caption,image in items:
        plates.append(f'<figure><img loading="lazy" src="{image}" alt="{escape(caption)}"><figcaption><small>FRAME {n}</small><h2>{escape(caption)}</h2><a href="{image}" download>Download JPEG</a> · <button class="jump" data-ref="{n}">Review #{n}</button></figcaption></figure>')
    return f'<section id="{id}" hidden><header><div class="eyebrow">Creative Field Notes / Selected edits</div><h1>{title}</h1><p>{description}</p><p><a download href="{zipfile}">Download all five JPEGs</a></p></header><div class="plates">{"".join(plates)}</div></section>'
five=[('13','At the screen'),('12','Across the coffee table'),('18','Outside, in leather'),('15','At the table mic'),('05','Dinner with friends')]
speaking=[('24','Campaign strategy, from the front row'),('16','Mid-sentence'),('15','Listening at the table mic'),('17','Walking the room through the work'),('12','Across the coffee table')]
template=template.replace('<!--EDITIONS-->',section('best','Natural power.','Five finished profile photographs, from the first gesture to dinner with friends.','five/natural-power-five.zip',[(n,t,f'five/photos/{n}-finished.jpg') for n,t in five])+section('speakers','Speaking & conversation.','The wide shot keeps the slide and front row in the picture. The closer frames follow the hands, the work on the boards, and the pause to listen.','speaking/speaking-five.zip',[(n,t,f'speaking/{n}.jpg') for n,t in speaking]))
(out/'index.html').write_text(template.replace('<!--CARDS-->','\n'.join(cards)).replace('PHOTO_COUNT',str(len(cards))))
(out/'.nojekyll').touch()
