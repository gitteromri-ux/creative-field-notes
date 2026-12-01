"""Rebuild the finished profile edit from the approved, public board photos."""
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np
from zipfile import ZipFile
from html import escape

root=Path(__file__).resolve().parent
out=root/'docs/five'
# Native-pixel crop, RGB balance, shadow lift, highlight roll-off, saturation, contrast.
shots=[
 ('13','At the screen',(117,36,756,516),(0.987,1.001,1.022),.025,.012,.94,1.045,'The hand and its shadow','A closer horizontal frame keeps the shadow above your raised hand. The screen is slightly cooler; the shirt stays dark.'),
 ('12','Across the coffee table',(0,221,473,736),(1.004,1.000,.991),.018,.025,.96,1.035,'Across the coffee table','The crop keeps both sets of hands and loses most of the wall. A small lift in the shadows separates the dark sleeve from the sofa.'),
 ('18','Outside, in leather',(15,82,618,835),(.993,1.000,1.009),.004,.034,.94,1.10,'Outside, in leather','Less lintel, more jacket. Slightly deeper blacks give the leather definition without losing the reflection in the glasses.'),
 ('15','At the table mic',(26,72,511,725),(1.012,1.001,.985),.035,.035,.94,1.035,'At the table mic','The window is held back and the shirt shadows opened slightly. The frame ends below the book, keeping your clasped hands in the picture.'),
 ('05','Dinner with friends',(0,94,800,563),(.987,1.002,1.014),.018,.033,.95,1.038,'Dinner with friends','The crop takes out ceiling rather than people. The room stays warm without pushing faces toward orange.')]
def finish(row):
 n,name,box,gain,lift,roll,sat,contrast,*_=row
 im=Image.open(root/f'docs/photos/{n}.jpg').convert('RGB').crop(box)
 x=np.asarray(im,dtype=float)/255
 x=np.clip(x*np.array(gain),0,1)
 y=x@np.array([.2126,.7152,.0722]); adj=((y-.44)*(contrast-1)+lift*(1-y)**3-roll*y**4)*np.minimum(1,y/.065)
 rgb=y[...,None]+sat*(x-y[...,None])+adj[...,None]
 img=Image.fromarray(np.uint8(np.clip(rgb,0,1)*255+.5)).filter(ImageFilter.UnsharpMask(.65,32,4))
 fn=f'{n}-finished.jpg';img.save(out/'photos'/fn,quality=95,subsampling=0,optimize=True)
 return fn,img.size
figs=[]
with ZipFile(out/'natural-power-five.zip','w') as bundle:
 for i,row in enumerate(shots,1):
  fn,(w,h)=finish(row); n,name,*_,title,detail=row
  bundle.write(out/'photos'/fn,f'{i:02}-{fn}')
  figs.append(f'''<figure class="plate" id="frame-{n}"><a class="picture" href="photos/{fn}"><img src="photos/{fn}" width="{w}" height="{h}" alt="{escape(title)}" {'fetchpriority="high"' if i==1 else 'loading="lazy"'}></a><figcaption><div class="cap"><span class="ordinal">0{i} / 05</span><h2>{escape(title)}</h2></div><p>{escape(detail)}</p><div class="links"><a download href="photos/{fn}">Save finished photo</a><a href="../photos/{n}.jpg">View original board photo</a><a href="../#photo-{n}">Board #{n}</a></div></figcaption></figure>''')
base=(out/'index.html').read_text().split('<main id="main">')[0].replace('Five frames |','Natural power |')
main='<main id="main"><section class="lead"><div class="intro"><span class="folio">Best Five / Profile edit</span><h1>Natural <span>power.</span></h1><p>Speaking, listening, out with friends. Five photographs, edited in their original light.</p><a class="back" href="natural-power-five.zip" download>Download all five JPEGs</a></div>'+figs[0]+'</section>'
for i in [1,3]: main+='<section class="pair">'+''.join(figs[i:i+2])+'</section>'
(out/'index.html').write_text(base+main+'</main><footer><span class="folio">Five photographs</span><a href="../">Back to the review board</a></footer></div></body></html>\n')
