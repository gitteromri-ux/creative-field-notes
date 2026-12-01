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
speaking=[('24','The talk / petrol-blue overshirt'),('16','Mid-sentence / olive knit polo'),('13','At the screen / washed-black denim'),('02','The workshop / indigo over charcoal'),('12','In conversation / deep-teal henley')]
template=template.replace('<!--EDITIONS-->',section('best','Natural power.','Five finished profile photographs, from the first gesture to dinner with friends.','five/natural-power-five.zip',[(n,t,f'five/photos/{n}-finished.jpg') for n,t in five])+section('speakers','Speaking.','Five real speaking photographs with digitally restyled clothing. The original photograph is available under every look.','speaking/wardrobe/five-speaking-photos.zip',[(n,t,f'speaking/wardrobe/{n}.png') for n,t in speaking]))
from zipfile import ZipFile
stages=[
    ('01','The theater keynote','Rows of seats lead toward the stage; a large screen gives the balcony a clear view of the speaker.'),
    ('02','In the round','A side-stage view keeps the speaker close and the curve of the auditorium visible behind him.'),
    ('03','On the panel','Two panelists listen while the speaker makes his point, with the upper tiers visible beyond the stage.'),
    ('04','The blue room','A full-length frame catches the speaker crossing a blue-lit stage above the front row.'),
    ('05','A question from the aisle','A hand goes up. The speaker leans toward the question, with the balconies lit behind him.'),
]
with ZipFile(out/'stage/stage-concepts.zip','w') as bundle:
    for n,title,desc in stages:
        bundle.write(out/f'stage/{n}.jpg',f'{n}-{title.lower().replace(" ","-")}.jpg')
plates=''.join(f'<figure><img loading="{"eager" if n=="01" else "lazy"}" src="stage/{n}.jpg" width="1672" height="941" alt="{escape(desc)}"><figcaption><small>STAGE CONCEPT {n} / 05</small><h2>{title}</h2><p>{desc}</p><a download href="stage/{n}.jpg">Download illustration</a></figcaption></figure>' for n,title,desc in stages)
stage=f'<section id="stage" hidden><header><div class="eyebrow">Creative Field Notes / Stage concepts</div><h1>On stage.</h1><p>Five illustrated speaking scenes featuring Omri Gitter. Imagined venues and audiences, not photographs of actual events.</p><p><a download href="stage/stage-concepts.zip">Download all five illustrations</a></p></header><div class="plates">{plates}</div></section>'
template=template.replace('</section><!--EDITIONS-->', '</section>') if '<!--EDITIONS-->' in template else template
template=template.replace('<script>',stage+'\n<script>',1)
(out/'index.html').write_text(template.replace('<!--CARDS-->','\n'.join(cards)).replace('PHOTO_COUNT',str(len(cards))))
(out/'.nojekyll').touch()
