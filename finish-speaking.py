"""Create five native-resolution photographic edits. No compositing or inpainting."""
from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np

root=Path(__file__).resolve().parent/'docs'
out=root/'speaking';out.mkdir(exist_ok=True)
# Number, native-pixel box, RGB balance, gamma, contrast, saturation.
frames=[
 ('24',(35,91,1024,751),(1.00,1.00,1.015),.97,1.035,.96),
 ('16',(0,65,532,738),(1.014,1.002,.985),.99,1.025,.94),
 ('15',(13,68,525,712),(1.012,1.002,.986),.955,1.03,.96),
 ('17',(99,94,974,750),(1.008,1.0,.994),.97,1.03,.97),
 ('12',(0,235,473,661),(1.003,1.0,.998),.975,1.035,.96)]
with ZipFile(out/'speaking-five.zip','w') as bundle:
 for n,box,gain,gamma,contrast,sat in frames:
  src=Image.open(root/'photos'/f'{n}.jpg').convert('RGB').crop(box)
  x=np.clip(np.asarray(src)/255*np.array(gain),0,1)
  y=x@np.array([.2126,.7152,.0722]);target=np.clip((y**gamma-.45)*contrast+.45,0,1)
  rgb=np.clip(target[...,None]+sat*(x-y[...,None]),0,1)
  im=Image.fromarray(np.uint8(rgb*255+.5)).filter(ImageFilter.UnsharpMask(.65,25,4))
  f=out/f'{n}.jpg';im.save(f,quality=95,subsampling=0,optimize=True);bundle.write(f,f.name)
