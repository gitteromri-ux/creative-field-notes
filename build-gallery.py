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
        plates.append(f'<figure><img loading="lazy" src="{image}" alt="{escape(caption)}"><figcaption><small>FRAME {n}</small><h2>{escape(caption)}</h2><a href="{image}" download>Download photo</a> · <button class="jump" data-ref="{n}">Review original #{n}</button></figcaption></figure>')
    return f'<section id="{id}" hidden><header><div class="eyebrow">Creative Field Notes / Selected edits</div><h1>{title}</h1><p>{description}</p><p><a download href="{zipfile}">Download all five photos</a></p></header><div class="plates">{"".join(plates)}</div></section>'
five=[('13','At the screen'),('12','Across the coffee table'),('18','Outside, in leather'),('15','At the table mic'),('05','Dinner with friends')]
speaking=[('24','Campaign strategy'),('16','Mid-sentence'),('13','At the screen'),('02','Workshop notes'),('12','Across the table')]
template=template.replace('<!--EDITIONS-->',section('best','Natural power.','Five finished profile photographs, from the first gesture to dinner with friends.','five/natural-power-five.zip',[(n,t,f'five/photos/{n}-finished.jpg') for n,t in five])+section('speakers','Speaking.','Five moments from the original photographs.','speaking/speaking-five.zip',[(n,t,f'speaking/{n}.jpg') for n,t in speaking]))
stage='''<section id="stage" hidden><header><div class="eyebrow">Creative Field Notes / Frame 24</div><h1>Campaign strategy.</h1></header><figure class="leadphoto"><img fetchpriority="high" src="speaking/campaign-talk.jpg" alt="Omri holding a microphone beside a campaign strategy slide, with presentation boards and audience members in the foreground." width="912" height="684"><figcaption><a download href="speaking/campaign-talk.jpg">Save this photo</a><a href="photos/24.jpg">View uncropped frame</a><button class="jump" data-ref="24">Review #24</button></figcaption></figure></section>'''
template=template.replace('</section><!--EDITIONS-->', '</section>') if '<!--EDITIONS-->' in template else template
template=template.replace('<script>',stage+'\n<script>',1)
(out/'index.html').write_text(template.replace('<!--CARDS-->','\n'.join(cards)).replace('PHOTO_COUNT',str(len(cards))))
(out/'.nojekyll').touch()
