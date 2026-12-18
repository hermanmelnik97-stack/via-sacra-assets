import os,sys,math,glob,json,ctypes as ct,subprocess
from functools import lru_cache as cache
import cv2,numpy as np
from PIL import Image,ImageDraw, ImageOps
sys.path[:0]=['src/film','src/tools']
import tex,paper,scene
from timing import *
cv2.setNumThreads(1)
W,H=1080,1920
ink=(49,28,21);red=(145,39,26); gold=(229,180,73);iv=(255,238,191);blue=(24,47,101)
lib=ct.CDLL('./blend.so');ptr=ct.c_void_p
lib.over.argtypes=[ptr,ptr]+[ct.c_int]*4
lib.glint.argtypes=[ptr,ct.c_int,ct.c_int,ct.c_float]
def mix(out,src,x=0,y=0,a=1):
 if a<=0:return
 x=int(round(x));y=int(round(y));h,w=src.shape[:2];x1,y1=max(x,0),max(y,0);x2,y2=min(out.shape[1],x+w),min(out.shape[0],y+h)
 if x2<=x1 or y2<=y1:return
 q=out[y1:y2,x1:x2];s=np.ascontiguousarray(src[y1-y:y2-y,x1-x:x2-x])
 lib.over(q.ctypes.data,s.ctypes.data,x2-x1,y2-y1,out.strides[0],int(min(a,1)*256))
def smooth(x):
 x=min(1.,max(0.,x));return x*x*(3-2*x)
def label(d,xy,s,size,col=ink,face='fell',limit=858,stroke=0):
 f=tex.font(face,size)
 while d.textlength(s,font=f)>limit:size-=1;f=tex.font(face,size)
 box=d.textbbox((0,0),s,font=f);d.text((xy[0]-(box[2]+box[0])/2,xy[1]-(box[3]+box[1])/2),s,font=f,fill=col,stroke_width=stroke,stroke_fill=ink)
def star(d,x,y,r,col=gold,edge=ink,points=8):
 d.polygon([(x+r*math.cos(i*math.pi/points)*(1 if i%2==0 else .42),y+r*math.sin(i*math.pi/points)*(1 if i%2==0 else .42)) for i in range(points*2)],fill=col,outline=edge,width=2)
EXCLUDED=set(json.load(open('policy.json'))['excluded_props'])
def prop(n):
 if n in EXCLUDED:raise ValueError('Excluded prop: '+n)
 return Image.open(glob.glob('src/kit/props/*/'+n+'.png')[0]).convert('RGBA')
def png(n,im):im.save('art/'+n+'.png')
def design():
 os.makedirs('art',exist_ok=True)
 sky=tex.sky(W,1420,71,1200,82,0)
 night=tex.land(W,1420,1000,'grass',71)
 night[930:]=cv2.addWeighted(night[930:],.56,sky[930:],.44,0)
 night[:945]=sky[:945];png('night',Image.fromarray(night))
 land=tex.land(W,1420,975,'meadow',131);png('land',Image.fromarray(land))
 paperbg=paper.vellum(W,H,31)
 leaf=tex.gold_leaf(W,1420,38,61)
 lap=tex.sky(W,1420,21,1400,42,0)
 for n,b in [('leaf',leaf),('lap',lap),('vellum',paperbg[:1420])]:png(n,Image.fromarray(b))
 for n,wall,c in [('room',(216,180,130),[(165,61,44),(235,202,151)]),('dusky',(92,86,109),[(73,55,68),(134,117,127)])]:
  bg=scene.paint_interior(W,1420,1040,dict(wall=wall,floor=c),22)
  bg=cv2.addWeighted(bg,.92,paperbg[:1420],.08,0)
  for y in [210,962]:
   for k,col in [(34,ink),(27,red if n=='room' else blue),(10,gold),(3,ink)]:cv2.line(bg,(0,y),(1080,y),col,k)
  png(n,Image.fromarray(bg))
 # illuminated folio surround and lower text block
 canvas=Image.fromarray(paperbg).convert('RGBA');d=ImageDraw.Draw(canvas)
 d.rectangle((0,0,W,1368),fill=(34,55,114))
 for off,col in [(0,ink),(5,gold),(14,ink),(18,(166,50,33)),(39,ink),(43,(223,178,77)),(50,ink),(55,(0,0,0,0))]:
  d.rounded_rectangle((off,62+off,W-off,1980),radius=430-off,fill=col)
  d.rectangle((off,525,W-off,1362),fill=col)
 for i in range(2):
  x=102 if not i else 978
  star(d,x,121,52,iv);star(d,x,121,31,red)
  for a in range(6):
   t=math.pi*a/3;xx=x+69*math.cos(t);yy=121+69*math.sin(t);d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=gold)
 for side in [0,1]:
  for j in range(19):
   a=math.pi/2*(j+.5)/19;x=430-401*math.cos(a);y=492-401*math.sin(a);x=W-x if side else x
   d.ellipse((x-5,y-5,x+5,y+5),fill=iv,outline=ink)
 for x in range(433,655,27):d.ellipse((x-5,86,x+5,96),fill=iv)
 canvas.paste(Image.fromarray(paperbg[1360:]),(0,1360));d=ImageDraw.Draw(canvas)
 for y,c,w in [(1361,ink,23),(1361,gold,15),(1361,red,5),(1381,red,3),(1771,red,3),(1781,gold,3)]:d.line((33,y,W-33,y),fill=c,width=w)
 for x in [125,955]:
  star(d,x,1826,23,red);star(d,x,1826,13,gold)
 label(d,(540,1826),'V I A   S A C R A',39,red,'fell')
 for x0,x1 in [(175,341),(739,905)]:
  d.line((x0,1826,x1,1826),fill=ink,width=2)
  d.line((x0,1833,x1,1833),fill=gold,width=3)
 border=Image.fromarray(tex.border(W,H,39));canvas.alpha_composite(border)
 png('frame',canvas)
 # individual painted emblems
 ball=Image.new('RGBA',(300,300));d=ImageDraw.Draw(ball)
 for r,col in [(149,ink),(142,(167,90,18)),(133,(249,192,50)),(127,(122,66,21)),(124,(232,164,37))]:d.ellipse((150-r,150-r,150+r,150+r),fill=col)
 for j in range(80):
  r=112-j;v=150-j*.51;d.ellipse((v-r,v-r,v+r,v+r),fill=(235+int(.25*j),172+j,38+int(1.34*j)))
 d.arc((48,48,252,252),15,85,fill=(147,76,15),width=10);star(d,96,88,36,(255,251,210),None,4)
 arr=np.array(ball);arr[:,:,:3]=tex.pigment(arr[:,:,:3],19,.16);png('ball',Image.fromarray(arr))
 moon=Image.new('RGBA',(320,320));d=ImageDraw.Draw(moon);d.ellipse((3,3,317,317),fill=gold,outline=ink,width=7);d.ellipse((79,-43,347,251),fill=(0,0,0,0),outline=ink,width=4);star(d,207,110,49,iv)
 png('moon',moon)
 cloud=Image.fromarray(tex.cloud_sprite(530,208,15));png('cloud',cloud)
 # house with recessed gold window
 house=Image.fromarray(scene.paint_interior(630,1130,1130,dict(wall=(205,150,106)),4)).convert('RGBA')
 d=ImageDraw.Draw(house);d.rectangle((0,0,630,1130),outline=ink,width=12)
 for y in (18,866,1107):
  d.rectangle((0,y,629,y+19),fill=red,outline=ink,width=4)
 for j in range(18):d.arc((j*40-42,37,j*40,90),0,180,ink,width=6)
 win=prop('window-shutters').resize((521,580),Image.Resampling.LANCZOS)
 ar=np.array(win);b,g,r=[ar[:,:,i].astype(int) for i in [2,1,0]];mask=(b>r*1.35)&(b>45)
 ar[mask,:3]=np.column_stack([np.minimum(255,b[mask]+100),np.minimum(229,b[mask]+53),b[mask]*.45])
 house.alpha_composite(Image.fromarray(ar),(54,182));png('wall',house)
 roof=Image.new('RGBA',(740,202));d=ImageDraw.Draw(roof)
 d.polygon([(4,196),(142,7),(598,7),(736,196)],fill=red,outline=ink,width=11)
 for j in range(11):d.line((152+43*j,14,30+67*j,185),fill=(220,95,56),width=6)
 d.rectangle((10,177,730,199),fill=(213,132,52),outline=ink,width=6);png('roof',roof)
 # cap follows the outline of the old man's head
 cap=Image.new('RGBA',(480,300));d=ImageDraw.Draw(cap)
 d.polygon([(76,205),(127,105),(233,34),(322,14),(388,60),(456,192),(375,229),(153,247),(221,125)],fill=(180,36,23),outline=ink,width=7)
 d.line([(220,125),(269,83),(272,88),(262,133)],fill=ink,width=5)
 d.ellipse((33,167,122,258),fill=iv,outline=ink,width=6)
 d.polygon([(143,186),(205,155),(304,141),(395,143),(464,175),(471,241),(385,221),(290,220),(209,240),(155,263)],fill=iv,outline=ink,width=7)
 png('cap',cap)
 if not os.path.isfile('cast/A.png'):return
 for i,n in enumerate(['A','D','E','N','F','G','P']):
  a=Image.open('cast/'+n+'.png');a=a.crop((0,0,a.width,int(a.height*.39)));a.thumbnail((670,680))
  med=Image.new('RGBA',(600,600));d=ImageDraw.Draw(med);d.ellipse((1,1,598,598),fill=ink);d.ellipse((10,10,590,590),fill=gold);d.ellipse((28,28,572,572),fill=red if i%2 else blue,outline=ink,width=7)
  for j in range(48):
   x=300+279*math.cos(j*math.pi/24);y=300+279*math.sin(j*math.pi/24);d.ellipse((x-5,y-5,x+5,y+5),fill=iv)
  image=Image.new('RGBA',med.size);image.alpha_composite(a,(int(300-a.width*(.38 if n in 'NEF' else .5)),48));m=Image.new('L',med.size);ImageDraw.Draw(m).ellipse((35,35,565,565),fill=255);med.paste(Image.alpha_composite(med,image),mask=m);png('med'+n,med)
if __name__=='__main__':design()
