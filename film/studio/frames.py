from design import *
from functools import lru_cache
import random
styles=['vine','roses','plumes','mosaic','braid','pearls','ivy','diamonds','laurel','scroll']
def strip(style,L):
 w=45;im=Image.new('RGB',(w,L),ink);d=ImageDraw.Draw(im);rng=random.Random(44)
 green=(39,77,64);rose=(186,69,55);leaf=(121,137,72);cream=(238,213,167);lapis=(36,66,120)
 base=dict(vine=cream,roses=lapis,plumes=cream,mosaic=red,braid=green,pearls=red,ivy=cream,diamonds=blue,laurel=green,scroll=cream)[style]
 d.rectangle((3,0,41,L),fill=base)
 for x in (4,40):d.line((x,0,x,L),fill=gold,width=3)
 def disc(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=ink,width=1)
 def almond(x,y,dx,dy,c):
  p=[(x,y),(x+dx*.32-dy*.21,y+dy*.32+dx*.21),(x+dx*.72-dy*.15,y+dy*.72+dx*.15),(x+dx,y+dy),(x+dx*.63+dy*.21,y+dy*.63-dx*.21),(x+dx*.2+dy*.16,y+dy*.2-dx*.16)]
  d.polygon(p,fill=c,outline=ink);d.line((x,y,x+.72*dx,y+.72*dy),fill=gold,width=1)
 if style in ('vine','ivy','laurel'):
  for y in range(-60,L+80,84):
   d.line([(22+9*math.sin(math.pi*i/42),i+y) for i in range(85)],fill=ink,width=4)
   for i in (0,42):
    sign=1 if i else -1
    almond(22,y+i,sign*12,29,lapis if style=='ivy' else leaf)
    almond(22,y+i,-sign*13,18,rose if style=='ivy' else green if style=='vine' else cream)
   if style=='vine':
    for k in range(3):
     for j in range(3-k):disc(22+(j-1)*9+k*4,y+24+k*8,5,(89,55,96))
   elif style=='laurel':disc(22,y+34,6,gold)
   else:star(d,21,y+40,11,red)
 elif style=='roses':
  for j,y in enumerate(range(8,L+25,47)):
   for k in range(6):disc(22+9*math.cos(k*math.pi/3),y+9*math.sin(k*math.pi/3),7,rose if j%2 else cream)
   disc(22,y,6,gold);disc(22,y+23,4,gold)
 elif style in ('diamonds','mosaic'):
  for j,y in enumerate(range(-21,L+30,39)):
   d.polygon([(6,y),(22,y+20),(38,y),(22,y-20)],fill=gold if j%2 else cream,outline=ink,width=2)
   if style=='diamonds':disc(22,y,7,red if j%2 else green)
   else:star(d,22,y,11,blue,ink,4)
 elif style=='braid':
  for q,c in [(0,gold),(math.pi,cream)]:
   pts=[(22+11*math.sin(y*.086+q),y) for y in range(L)]
   d.line(pts,fill=ink,width=10);d.line(pts,fill=c,width=6)
  for y in range(18,L,37):disc(22,y,4,rose)
 elif style=='pearls':
  for y in range(9,L+15,28):
   disc(22,y,10,cream);disc(20,y-3,3,gold)
 else:
  from pages import sprig
  a=sprig().resize((37,337),Image.Resampling.LANCZOS)
  for y in range(0,L,337):im.paste(a,(4,y),a)
  if style=='scroll':
   for y in range(0,L,168):disc(22,y,12,gold);star(d,22,y,11,blue)
 return tex.pigment(np.asarray(im),29,.31).astype(np.uint8)
@lru_cache(12)
def margin(name):
 im=Image.new('RGB',(1080,1920));a=Image.fromarray(strip(name,1920));b=Image.fromarray(strip(name,1080)).transpose(Image.Transpose.ROTATE_90)
 im.paste(a);im.paste(a.transpose(Image.Transpose.ROTATE_180),(1035,0));im.paste(b);im.paste(b.transpose(Image.Transpose.ROTATE_180),(0,1875))
 d=ImageDraw.Draw(im)
 for x in (22,1057):
  for y in (22,1897):
   d.rectangle((x-22,y-22,x+22,y+22),fill=red if name in ['pearls','ivy','roses','diamonds'] else blue,outline=gold,width=3)
   star(d,x,y,20,gold);star(d,x,y,10,iv)
 return np.array(im)
def apply(f,name):
 if name=='native':return f
 m=margin(name);f[:45]=m[:45];f[-45:]=m[-45:];f[:,:45]=m[:,:45];f[:,-45:]=m[:,-45:]
 return f
