"""Layouts use source rectangles in 1080 x 1370 scene coordinates.
Each slot crops the source and fits its output window in a 1080 x 1920 page.
"""
from design import *
from functools import lru_cache
full=(0,0,1080,1370)
# name: palette, title baseline centre, caption centre, windows, border ornaments
templates={
 'plates':('paper',157,1530,[('plain',(57,260,966,1225),full)],'garland'),
 'whole':('wine',151,1567,[('box',(75,234,930,1180),full)],'bottom'),
 'portico':('jade',147,1587,[('arch',(76,259,928,1177),full)],'bottom'),
 'roundel':('paper',208,1522,[('circle',(81,383,918,918),(0,143,1080,1080))],'garland'),
 'diptych':('wine',252,1450,[('arch',(61,424,459,761),(4,245,535,889)),('arch',(560,424,459,761),(541,245,535,889))],'garland'),
 'triptych':('blue',144,1588,[('arch',(49,236,319,1182),(46,62,320,1192)),('arch',(381,236,318,1182),(380,62,320,1192)),('arch',(712,236,319,1182),(714,62,320,1192))],'bottom'),
 'notes':('paper',177,1578,[('box',(69,320,780,989),full),('circle',(877,426,141,141),(148,506,320,320)),('circle',(877,739,141,141),(380,506,320,320)),('circle',(877,1052,141,141),(624,506,320,320))],'bottom'),
 'lunette':('jade',1190,1440,[('arch',(62,72,956,949),(0,180,1080,1072))],'garland'),
 'registers':('blue',146,1562,[('soft',(91,223,898,398),(0,38,1080,479)),('box',(91,651,898,344),(0,524,1080,414)),('soft',(91,1025,898,315),(0,956,1080,379))],'bottom'),
 'gallery':('paper',157,1530,[('box',(78,303,924,243),(0,130,1080,284)),('arch',(61,580,302,593),(40,430,340,667)),('arch',(389,580,302,593),(370,430,340,667)),('arch',(717,580,302,593),(700,430,340,667)),('box',(99,1207,882,151),(0,1095,1080,185))],'garland'),
 'predella':('wine',151,1567,[('box',(80,281,920,822),(0,155,1080,965)),('circle',(136,1141,243,243),(91,394,266,266)),('circle',(418,1141,243,243),(402,100,266,266)),('circle',(701,1141,243,243),(664,276,266,266))],'bottom'),
 'seal_top':('jade',1325,1570,[('shield',(120,92,840,1066),full)],'top'),
 'choir':('paper',134,329,[('arch',(137,508,806,1024),full)],'sides'),
 'icon':('blue',144,1572,[('octagon',(82,289,916,1162),full)],'bottom'),
}
colors={'paper':((240,223,187),red,ink),'blue':((23,45,91),gold,iv),'jade':((19,63,59),gold,iv),'wine':((88,29,39),gold,iv)}
def outline(d,kind,box,fill):
 x,y,w,h=box;rect=(x,y,x+w-1,y+h-1)
 if kind=='arch':
  r=min(w//2,int(h*.34));d.pieslice((x,y,x+w-1,y+2*r),180,360,fill=fill);d.rectangle((x,y+r-1,x+w-1,y+h-1),fill=fill)
 elif kind=='circle':d.ellipse(rect,fill=fill)
 elif kind=='soft':d.rounded_rectangle(rect,42,fill=fill)
 elif kind=='octagon':
  c=int(.17*w);d.polygon([(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c)],fill=fill)
 elif kind=='shield':
  r=int(h*.19);d.rounded_rectangle((x,y,x+w,y+h-r),29,fill=fill);d.pieslice((x,y+h-2*r-4,x+w,y+h-2),0,180,fill=fill)
 else:d.rectangle(rect,fill=fill)
@lru_cache(20)
def mount(kind,w,h):
 m=Image.new('L',(w,h));outline(ImageDraw.Draw(m),kind,(0,0,w,h),255);return np.array(m)
@lru_cache(18)
def page(name,title):
 from pages import sprig
 palette,ty,cy,slots,deco=templates[name];col,accent,fg=colors[palette]
 if palette=='paper':
  a=Image.open('art/vellum.png');im=Image.new('RGB',(1080,1920));im.paste(a);im.paste(a.transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,1420))
 else:im=Image.fromarray(tex.pigment(np.full((1920,1080,3),col,np.float32),31,.24).astype('uint8'))
 d=ImageDraw.Draw(im)
 for i,c,w in [(14,ink,6),(20,gold,5),(30,accent,2)]:d.rectangle((i,i,1079-i,1919-i),outline=c,width=w)
 def vine(x,y,w,h,r):
  a=sprig().rotate(r,expand=True).resize((w,h),Image.Resampling.LANCZOS);im.paste(a,(x,y),a)
 if deco in ('bottom','garland','top'):vine(153,1700,774,96,90)
 if deco=='garland' and name in ('diptych','roundel'):vine(188,49,704,94,90)
 if deco=='sides':
  vine(22,469,119,1110,0);vine(939,469,119,1110,180);vine(106,1614,868,136,90)
 for kind,(x,y,w,h),src in slots:
  if kind=='plain':continue
  for a,c in [(12,ink),(9,gold),(4,(158,58,33)),(2,ink)]:outline(d,kind,(x-a,y-a,w+2*a,h+2*a),c)
  if kind=='arch':
   for xx in [x+w*.1,x+w*.9]:star(d,xx,y+.059*w,min(27,w*.052),gold)
  if kind=='octagon':
   for xx in (x+51,x+w-51):
    for yy in (y+51,y+h-51):star(d,xx,yy,37,gold)
 label(d,(540,ty),title,74,accent,'uncial',848)
 for x in (74,1006):star(d,x,ty,17,gold)
 label(d,(540,1833),'V I A   S A C R A',37,accent,'fell')
 for x in [206,874]:
  d.line((x-114,1845,x+114,1845),fill=accent,width=2);star(d,x,1845,11,gold)
 return np.array(im)
def compose(frame,name,title,line):
 from pages import words
 palette,_,cy,slots,_=templates[name];out=page(name,title).copy()
 for kind,(x,y,w,h),(sx,sy,sw,sh) in slots:
  view=frame[sy:sy+sh,sx:sx+sw]
  pic=cv2.resize(view,(w,h),interpolation=cv2.INTER_AREA if w<sw else cv2.INTER_LINEAR)
  cv2.copyTo(pic,mount(kind,w,h),out[y:y+h,x:x+w])
 mix(out,words(2 if palette=='paper' else 3,line),0,cy-99)
 return out
