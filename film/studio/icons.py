import os,math,io,random
import cv2,numpy as np,cairosvg
from PIL import Image,ImageDraw
import sys
sys.path.insert(0,'src/film')
import tex
rng=random.Random(67)
def paint(n,w,h,s):
 raw=cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><g stroke="#3b241b" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">{s}</g></svg>'.encode(),scale=1.6)
 a=np.array(Image.open(io.BytesIO(raw)).convert('RGBA').resize((w,h),Image.Resampling.LANCZOS))
 y,x=np.indices((h,w),np.float32)
 def noise(i):return sum((tex.noise(h,w,t,i+t)-.5)*v for t,v in [(3,1.35),(10,2.4),(26,4.4)])
 a=cv2.remap(a,x+noise(17),y+noise(35),cv2.INTER_LINEAR)
 d=tex.noise(h,w,2,11)*.19+tex.noise(h,w,7,92)*.26+tex.noise(h,w,25,5)*.24+tex.noise(h,w,71,109)*.21
 b=a[:,:,:3].astype(float)
 b=b*(.53+d[:,:,None])+np.random.default_rng(16).normal(0,7,(h,w,1))
 a[:,:,:3]=np.clip(b,0,255)
 Image.fromarray(a).save('art/'+n+'.png')
from PIL import ImageFilter
import glob
for p in glob.glob('src/kit/creatures/angels/*.png'):
 im=Image.open(p).convert('RGBA')
 n=os.path.basename(p)
 if n=='seraph.png':
  mask=Image.new('L',im.size);d=ImageDraw.Draw(mask)
  d.polygon([(76,0),(95,77),(115,143),(164,165),(153,119),(166,82),(175,69),(163,44),(125,0)],fill=255)
  d.polygon([(341,0),(277,0),(251,30),(241,58),(224,71),(251,92),(266,124),(265,159),(322,121),(334,45)],fill=255)
  a=np.array(im);a[:,:,3][np.array(mask)>0]=0
  Image.fromarray(a).save('art/fold.png')
  m=Image.new('L',im.size);d=ImageDraw.Draw(m)
  d.polygon([(143,359),(151,289),(149,227),(155,185),(171,161),(194,164),(213,185),(201,239),(185,310),(152,363)],fill=255)
  wing=np.array(im);wing[:,:,3]=np.minimum(wing[:,:,3],np.array(m));Image.fromarray(wing).crop((140,155,216,364)).save('art/pinion.png')
 im.resize((im.width*2,im.height*2),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(2,96,4)).save('art/'+n)
paint('ember',210,210,'<path fill="#9c311f" d="M25 92L76 49L136 40L189 86L175 139L114 174L49 157Z"/><path fill="#ffb02c" d="M25 92L83 116L125 97L136 40L76 49Z"/><path stroke="#fcdc72" fill="none" d="M50 86L85 98L104 83L106 58M85 99L79 149M122 95L163 110L179 94"/>')
paint('caritas',530,670,'<path fill="#d3491f" d="M159 292C66 176 242 143 182 56Q283 80 255 185Q349 115 320 12C452 128 353 182 375 239Q426 221 431 160Q460 297 335 338Z"/><path fill="#ffcb4b" d="M194 296Q166 238 213 193L237 262L328 152L302 302Z"/><path fill="#a52420" d="M265 305C36 99 -115 422 265 645C655 422 489 102 265 305Z"/><path fill="#d94024" stroke="#f4b955" d="M265 344C81 136 -72 422 265 615C605 422 450 140 265 344Z"/><path fill="none" stroke="#ffe3a3" stroke-width="14" d="M97 378Q95 289 162 300"/>')
s=''
for j in range(64):
 s+=f'<path transform="rotate({360*j/64} 505 505)" fill="#f3bf52" stroke-width="2" d="M478 250L505 {7 if j%2==0 else 76}L532 250Z"/>'
s+='<circle cx="505" cy="505" r="288" fill="#b03825"/><circle cx="505" cy="505" r="267" fill="#f7be4d"/><circle cx="505" cy="505" r="244" fill="#ffecb7"/><path fill="#ab341e" d="M475 334H535V430H638V490H535V675H475V490H372V430H475Z"/>'
paint('glory',1010,1010,s)
import shutil;shutil.copyfile("src/kit/props/architecture-furniture/throne.png","art/seat.png")
paint('seat',587,800,'''<path fill="#d39335" d="M75 635V202L293 18L512 202V635Z"/><path fill="#9d2d23" d="M104 602V216L293 59L483 216V602Z"/><path fill="#284777" d="M131 555V235L293 101L455 235V555Z"/><path fill="#cf4726" d="M77 493Q285 452 510 493L567 604H20Z"/><path fill="#eaba5a" d="M20 590H567V738H20Z"/><path fill="#923125" d="M39 610H548V692H39Z"/><path fill="#de923c" d="M19 740H565V787H19Z"/>'''+''.join(f'<path fill="#e9ac49" d="M{x} 724V368L{x+52} 367V724Z"/><circle fill="#efc663" cx="{x+26}" cy="350" r="36"/><path fill="#204866" d="M{x+15} 448H{x+37}V685H{x+15}Z"/>' for x in (21,514))+''.join(f'<circle cx="{x}" cy="648" r="17" fill="#edbe50"/>' for x in range(132,480,65)))
