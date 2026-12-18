from design import *
import cairosvg,io
from functools import lru_cache
# Illustration box, heading, two-line caption centre and folio treatment.
pages=[
 (30,32,1020,1310,1430,1600,'gate'),
 (167,312,864,1096,178,1552,'initial'),
 (63,517,954,1212,151,341,'rubric'),
 (16,45,1048,1329,1454,1611,'midnight'),
 (68,262,944,1197,143,1615,'relic'),
 (101,110,878,1114,1329,1530,'seal')]
sequence=json.load(open('layouts.json'))
@lru_cache(None)
def sprig():
 s=''
 for j in range(4):
  c=['#255184','#a94536','#38665c','#365282'][j]
  s+=f'<g transform="translate(0 {j*265})"><path d="M75 270 C-28 173 161 112 74 1" stroke="#43291e" fill="none" stroke-width="8"/><path d="M75 270 C-28 173 161 112 74 1" stroke="#da9c48" fill="none" stroke-width="4"/>'
  for tr in ['translate(4 0)','translate(146 269) rotate(180)']:
   s+=f'<g transform="{tr}"><path fill="{c}" d="M75 144 C80 96 10 102 23 48 Q37 16 63 42 Q28 40 49 67 Q57 36 85 60 Q61 60 72 88 Q86 76 94 82 Q83 112 75 144Z"/><path d="M75 134 Q73 104 44 82 Q32 71 33 60 M71 117 Q58 83 63 72" fill="none" stroke="#e5b866" stroke-width="2"/><circle cx="23" cy="106" r="7" fill="#ecb44b"/><circle cx="11" cy="125" r="4" fill="#ecb44b"/></g>'
  s+='<g transform="translate(75 136)">'
  for k in range(6):s+=f'<ellipse cy="-15" rx="11" ry="15" transform="rotate({60*k})" fill="#b53928"/>'
  s+=' <circle r="12" fill="#ecc86b"/></g></g>'
 raw=cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="150" height="1060"><g stroke="#45281d" stroke-width="2.4">{s}</g></svg>'.encode(),scale=2)
 return Image.open(io.BytesIO(raw)).convert('RGBA')
@lru_cache(None)
def sheet(k):
 x,y,w,h,ty,cy,mode=pages[k]
 dark=k in (3,4)
 im=Image.fromarray(np.vstack([bgpage(),bgpage()[0:500]])).convert('RGBA')
 if dark:
  a=np.array(im);a[:,:,:3]=tex.pigment(np.full((1920,1080,3),[18,35,77] if k==3 else [81,26,34],np.float32),17,.19);im=Image.fromarray(a)
 d=ImageDraw.Draw(im);accent=gold if dark else red
 def vine(x,y,w,h,rot=0):
  a=sprig().rotate(rot,expand=True).resize((w,h),Image.Resampling.LANCZOS);im.alpha_composite(a,(x,y))
 def line(y,x0,x1):
  d.line((x0,y,x1,y),fill=accent,width=3)
  for xx in (x0,x1):star(d,xx,y,10,gold)
 def edge(n,c,t):d.rectangle((n,n,1079-n,1919-n),outline=c,width=t)
 edge(13,accent,3);edge(23,gold,3)
 if k==0:
  im.paste(Image.open('art/frame.png').crop((0,0,1080,1369)),(0,0))
  vine(135,1712,810,108,90)
 elif k==1:
  vine(6,106,158,1350)
  vine(62,1687,967,143,90)
  line(276,172,1020)
  for off,c in [(14,ink),(11,gold),(6,red),(3,ink)]:d.rectangle((x-off,y-off,x+w+off,y+h+off),outline=c,width=4)
  for xx in [x,x+w]:
   for yy in [y,y+h]:star(d,xx,yy,27,gold)
 elif k==2:
  for xx in [100,980]:
   for yy in [104,192]:star(d,xx,yy,19,gold)
  line(232,131,949)
  for off,c in [(21,ink),(17,red),(9,gold),(4,ink)]:d.rectangle((x-off,y-off,x+w+off,y+h+off),outline=c,width=8)
  vine(124,1757,832,112,90)
 elif k==3:
  for off,c in [(13,gold),(7,red),(3,gold)]:d.rectangle((x-off,y-off,x+w+off,y+h+off),outline=c,width=5)
  for xx in [83,997]:
   for yy in range(1435,1795,90):star(d,xx,yy,16,gold)
  line(1743,205,875)
 elif k==4:
  for off,c in [(18,ink),(15,gold),(6,blue),(3,gold)]:d.rounded_rectangle((x-off,y-off,x+w+off,y+h+off),radius=144+off,outline=c,width=6)
  for xx in [89,991]:
   for yy in [285,1438]:star(d,xx,yy,36,gold);star(d,xx,yy,18,red)
  line(1750,202,878)
 elif k==5:
  for off,c in [(12,ink),(9,gold),(4,red)]:d.rectangle((x-off,y-off,x+w+off,y+h+off),outline=c,width=5)
  vine(0,84,95,1168);vine(986,84,95,1168,180);vine(90,1680,900,128,90)
  line(1402,217,863)
 if k!=0:label(d,(540,1833 if not dark else 1823),'V I A   S A C R A',37,accent,'fell')
 else:label(d,(540,1847),'V I A   S A C R A',33,red,'fell')
 return np.array(im)
def bgpage():return np.array(Image.open('art/vellum.png'))
@lru_cache(40)
def heading(k,s):
 im=Image.new('RGBA',(1080,182));d=ImageDraw.Draw(im)
 if k==1:
  d.rectangle((166,10,321,165),fill=blue,outline=ink,width=5);d.rectangle((174,18,313,157),outline=gold,width=5)
  label(d,(244,89),s[0],115,gold,'uncial',127)
  f=tex.font('uncial',66);d.text((338,91),s[1:],fill=red,font=f,anchor='lm')
 else:label(d,(540,90),s,77 if k in (2,4,5) else 68,gold if k in (3,4) else red,'uncial',813)
 return paper.treat(np.array(im),31)
@lru_cache(58)
def words(k,s):
 im=Image.new('RGBA',(1080,204));d=ImageDraw.Draw(im);lines=s.split('/')
 for j,t in enumerate(lines):
  label(d,(540,99+(j-(len(lines)-1)/2)*82),t,73,iv if k in (3,4) else ink,'fell',850)
 return paper.treat(np.array(im),32)
@lru_cache(None)
def corners(w,h):
 m=Image.new('L',(w,h));ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),radius=143,fill=255)
 return np.array(m)
def classic(f,k,title,s):
 x,y,w,h,ty,cy,mode=pages[k];base=sheet(k)
 if k==0:
  f[1368:]=base[1368:,:,:3];mix(f,base[:1368])
 else:
  pic=cv2.resize(f[:1370],(w,h),interpolation=cv2.INTER_AREA)
  f[:]=base[:,:,:3]
  if k==4:cv2.copyTo(pic,corners(w,h),f[y:y+h,x:x+w])
  else:f[y:y+h,x:x+w]=pic
 mix(f,heading(k,title),0,ty-90);mix(f,words(k,s),0,cy-99)
 return f
from panels import compose,templates
from frames import apply
classic_names={'gate':0,'initial':1,'rubric':2,'relic':4,'seal':5}
def layout(f,i,title,s,u=0,override=None):
 row=override or sequence[i]
 name,frame=row[3:] if len(row)>2 and u>=row[2] else row[:2]
 if name=='full':
  from presentation import finish
  # The legacy scene has 1370 active rows. Preserve its aspect ratio.
  f[112:]=f[:-112].copy()
  f[:112]=f[112:224][::-1]
  return finish(f,i,0,title,s,(name,frame))
 if name in templates:out=compose(f,name,title,s)
 else:out=classic(f,classic_names[name],title,s)
 return apply(out,frame)
