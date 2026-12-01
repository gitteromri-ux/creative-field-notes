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
 ('13',(89,22,789,531),(.994,1.00,1.014),.985,1.035,.95),
 ('02',(15,33,240,300),(0.990,1.0,1.016),.98,1.016,.93),
 ('12',(0,235,473,661),(1.003,1.0,.998),.975,1.035,.96)]
with ZipFile(out/'speaking-five.zip','w') as bundle:
 for n,box,gain,gamma,contrast,sat in frames:
  src=Image.open(root/'photos'/f'{n}.{"png" if n=="02" else "jpg"}').convert('RGB').crop(box)
  x=np.clip(np.asarray(src)/255*np.array(gain),0,1)
  y=x@np.array([.2126,.7152,.0722]);target=np.clip((y**gamma-.45)*contrast+.45,0,1)
  # Feathered dodge on the existing light, not a reconstruction of facial detail.
  cx,cy,sx,sy,amount={'24':(.82,.66,.085,.18,.019),'16':(.57,.30,.15,.25,.012),
      '13':(.69,.48,.14,.23,.017),'02':(.78,.32,.17,.22,.022),
      '12':(.78,.35,.15,.24,.016)}[n]
  yy,xx=np.mgrid[0:1:complex(0,src.height),0:1:complex(0,src.width)]
  target+=amount*np.exp(-.5*(((xx-cx)/sx)**2+((yy-cy)/sy)**2))*4*y*(1-y)
  rgb=np.clip(target[...,None]+sat*(x-y[...,None]),0,1)
  im=Image.fromarray(np.uint8(rgb*255+.5)).filter(ImageFilter.UnsharpMask(.65,25,4))
  f=out/f'{n}.jpg';im.save(f,quality=95,subsampling=0,optimize=True);bundle.write(f,f.name)
