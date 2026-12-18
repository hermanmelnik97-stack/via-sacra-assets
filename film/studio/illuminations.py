from design import *
from pages import sprig
import frames
cv2.setNumThreads(1)
W,H=1080,1920
wine=(106,30,38);jade=(21,70,62);lap=(29,52,117);honey=(249,203,100)
@cache(64)
def get(n):
 p=next(p for base in ['cast/','art/','src/kit/props/*/'] for p in glob.glob(base+n+'.png'))
 if n in EXCLUDED:raise ValueError(n)
 im=Image.open(p).convert('RGBA');return im.crop(im.getbbox())
@cache(4)
def ground(c):
 if c=='paper':a=paper.vellum(W,H,31)
 elif c=='gold':a=tex.gold_leaf(W,H,17,50)
 elif c=='sky':a=tex.sky(W,H,42,1970,120,0)
 elif isinstance(c,int):
  a=tex.land(W,H,c,'meadow',9);a[:c-160]=tex.sky(W,H,9,c,70,0)[:c-160]
 else:a=tex.pigment(np.full((H,W,3),c,np.float32),31,.35)
 return Image.fromarray(np.uint8(a)).convert('RGBA')
def init(c):
 global f,d
 f=ground(c).copy();d=ImageDraw.Draw(f)
def put(n,x,y,h,flip=False,base=False,rot=0):
 a=get(n) if type(n)==str else n
 a=a.resize((round(a.width*h/a.height),int(h)),Image.Resampling.LANCZOS)
 if flip:a=ImageOps.mirror(a)
 if rot:a=a.rotate(rot,resample=Image.Resampling.BICUBIC,expand=True)
 f.alpha_composite(a,(round(x-a.width/2),round(y-a.height*(1 if base else .5))))
def txt(s,y,size=86,col=ink,x=540,w=902,face='uncial',align='mm'):
 while True:
  font=tex.font(face,size)
  if font.getlength(s)<=w:break
  size-=1
 im=Image.new('RGBA',(W,size*2));dd=ImageDraw.Draw(im);b=dd.textbbox((x,size),s,font=font,anchor=align)
 dd.text((x,round(2*size-(b[1]+b[3])/2)),s,font=font,anchor=align,fill=col)
 f.alpha_composite(Image.fromarray(paper.roughen(np.array(im),np.random.default_rng(size),.95,8) if col in (honey,iv) else paper.treat(np.array(im),size)),(0,int(y-size)))
def line(y,x=540,w=610,c=red):
 d.line((x-w/2,y,x+w/2,y),fill=c,width=3)
 for xx in (x-w/2,x,x+w/2):star(d,xx,y,18 if xx==x else 10,gold)
def vine(x,y,h,rot=0):
 put(sprig(),x,y,h,rot=rot)
def ring(x,y,r,fill=blue):
 for dr,c in [(0,ink),(4,gold),(14,ink),(18,fill)]:
  rr=r-dr;d.ellipse((x-rr,y-rr,x+rr,y+rr),c)
def ft(y=1807,c=red):
 txt('V I A   S A C R A',y,37,c,face='fell')
 for x in (227,853):line(y,x,190,c)
def box(x,y,X,Y,c):
 for a,b in [(0,ink),(4,gold),(11,ink),(15,c)]:
  d.rectangle((x+a,y+a,X-a,Y-a),b)
def town(y):
 for n,x,h in [('house-roman',100,361),('church-bell-tower',301,523),('house-simple',502,309),('house-porch',731,282),('tower-house',912,431),('cypress',1008,324)]:put(n,x,y,h,base=True)
def diagonal():
 init(1370)
 put('cloud',172,727,124);put('cloud',922,938,146)
 put('I',309,1662,952,base=True)


 txt('Isaiah',215,96,honey,256,366)
 txt('6:6',321,77,iv,245,238,'fell-i')
 txt('A burning',1145,70,iv,785,408,'fell-i');txt('coal',1253,104,honey,785,398)
 put('flowers-white',749,1724,186);put('lily',916,1724,326)
 ft(c=iv)
def wheel():
 init(wine)
 txt('The nine orders',231,97,iv);line(346,c=gold)
 for i in range(32):
  a=i*math.pi/16
  star(d,540+465*math.sin(a),958+465*math.cos(a),15,gold)
 ring(540,958,437,jade)
 for i in range(8):
  a=i*math.pi/4;x=540+324*math.sin(a);y=958-324*math.cos(a)
  ring(x,y,126,iv)
 ring(540,958,209,blue)

 ft(c=honey)
def city():
 init(1270)
 put('cloud',130,540,105)
 txt('Myra',228,102,honey,324,423);txt('At nightfall',357,65,iv,324,471,'fell-i')
 town(1376);put('N',406,1710,1180,base=True);put('purse-red',650,806,139)
 put('cypress',945,1695,684,base=True);ft(c=iv)
def canopy():
 init(1260)
 put('eden',540,1513,1355,base=True)

 put('M',255,1698,823,base=True);put('E',831,1698,823,True,True)
 put('snake-green',536,1325,345)
 box(126,91,954,224,wine);txt('The forbidden fruit',155,75,iv,w=785)


def capital():
 init('paper')
 vine(119,896,1392)
 box(160,206,763,821,blue)
 for rr,col in [(280,ink),(274,gold),(261,red),(226,gold),(217,ink),(210,jade)]:
  d.ellipse((463-rr,512-rr,463+rr,512+rr),col)
 for i in range(32):
  a=i*math.pi/16
  star(d,463+243*math.sin(a),512+243*math.cos(a),13,iv)

 for x in [206,720]:
  for y in [251,774]:star(d,x,y,43,gold)
 for j,(s,c) in enumerate([('R',wine),('D',jade),('E',blue),('R',wine),('S',jade)]):
  box(771,206+124*j,995,325+124*j,c)
  txt(s,265+124*j,73,iv,883,197)
 txt('of Angels',981,127,red,562,807)
 line(1117,573,661)
 for j,s in enumerate(['In the traditional hierarchy','they stand closest','to God.']):
  txt(s,1244+j*113,76,ink if j<2 else red,567,800,'fell' if j<2 else 'fell-i')
 vine(545,1661,758,90);ft()
def herbal():
 init('paper')
 txt('The forbidden fruit',202,88,red)
 txt('Three possibilities',332,68,ink,face='fell-i')
 line(434,w=787)
 for j,(n,name,caption) in enumerate([('fig','Fig','Some thought it was a fig.'),('bunch','Grapes','Others suggested grapes.'),('pome','Apple','A familiar image today.')]):
  y=641+409*j;x=243 if j!=1 else 835;xx=674 if j!=1 else 397

  txt(name,y-56,93,blue if j!=1 else red,xx,503)
  txt(caption,y+69,58,ink,xx,566,'fell-i')
  if j<2:
   line(y+209,w=464)
 vine(540,1686,663,90);ft()
def registers_gift():
 init('sky')
 put('moon',831,192,185)
 txt('In secret',230,92,honey,360,526)
 txt('The gift',336,65,iv,349,472,'fell-i')
 put('N',309,1263,841,base=True)
 put('open',857,1134,730,base=True);put('roof',846,364,130)


 f.paste(ground('paper').crop((0,0,1080,822)),(0,1098))
 box(12,1043,1068,1185,wine)
 txt('Three daughters',1116,78,iv)
 for j,n in enumerate('ADE'):
  x=238+j*302
  ring(x,1404,138,wine)
 txt('A new life for each sister.',1630,76,ink,face='fell-i')
 ft()
def margin_isaiah():
 init('paper')
 f.paste(ground('sky').crop((0,0,458,1920)),(622,0))
 d.rectangle((606,0,623,1920),ink);d.rectangle((609,0,619,1920),gold)

 put('cloud',927,602,100)
 put('I',850,1467,1320,True,False)
 txt('Isaiah',237,118,red,331,453);txt('6:1–7',355,66,ink,334,370,'fell-i')
 line(458,332,358)
 for j,s in enumerate(['Isaiah is','terrified','because he','feels unworthy','to stand there.']):
  txt(s,576+101*j,76,ink if j!=1 else red,336,451,'fell')
 vine(334,1373,408,90)
 box(104,1618,973,1796,wine)
 txt('The vision of Isaiah',1705,73,iv,w=815)



# Static paint is cached within each renderer process. Moving figures stay upright.
TEMPLATES = {fn.__name__: fn for fn in
             (diagonal, wheel, city, canopy, capital, herbal, registers_gift, margin_isaiah)}
ROWS=json.load(open("layouts.json"))
CHOIRS="seraph cherub throne dominion virtue power principality archangel angel".split()

with open("build.json") as spec:
 WHEEL=json.load(spec).get("wheel", {})
RANK=WHEEL.get("rank", 1)
if not 1 <= RANK <= len(CHOIRS):
 raise ValueError("wheel.rank must be between 1 and 9")
FOCUS=CHOIRS[RANK-1]
AROUND=[n for n in CHOIRS if n != FOCUS]
TITLES=("I   ·   Seraphim","II   ·   Cherubim","III   ·   Thrones","IV   ·   Dominions",
        "V   ·   Virtues","VI   ·   Powers","VII   ·   Principalities","VIII   ·   Archangels","IX   ·   Angels")

@cache(3)
def background(name):
 TEMPLATES[name]()
 return np.array(f.convert("RGB"))

@cache(24)
def sprite(name):
 return np.array(get(name))

@cache(12)
def caption(s,face,color,height):
 im=Image.new("RGBA",(1080,225))
 pen=ImageDraw.Draw(im)
 lines=s.split("/")
 for j,line in enumerate(lines):
  label(pen,(540,112+(j-(len(lines)-1)/2)*70),line,height,color,face,882,2)
 return np.array(im)

def compose(i,t,stamp):
 row=ROWS[i]
 u=t*24/nf[i]
 name,edge=row[3:] if len(row)==5 and u>=row[2] else row[:2]
 if name not in TEMPLATES:return None
 out=background(name).copy()
 def show(n,x,y,h,angle=0,alpha=1,flip=False):
  stamp(out,sprite(n),x,y,h,angle=angle,a=alpha,flip=flip)
 if name=="wheel":
  # Reveal each choir in order, then emphasize the spoken name.
  reveal=smooth((t-WHEEL.get("cue", 2.53))/.54)
  for j,n in enumerate(AROUND):
   a=j*math.pi/4
   show(n,540+324*math.sin(a),958-324*math.cos(a),164,alpha=.12+.88*smooth((t-j*.14)/.36))
  show(FOCUS,540,958,262+69*reveal,alpha=.28+.72*reveal)
  if reveal<1:mix(out,caption(WHEEL.get('intro','The nine traditional/angelic orders'), 'fell-i',iv,66),0,1456,max(0,1-2*reveal))
  if reveal:
   cv2.circle(out,(540,958),198,honey,round(3+6*reveal),cv2.LINE_AA)
   mix(out,caption(TITLES[RANK-1],"uncial",honey,92),0,1456,max(0,2*reveal-1))
 elif name=="diagonal":
  k=smooth((u-.14)/.81)
  show("seraph",766-100*k,420+119*k,537+36*k,flip=True)
  show("ember",692-241*k,723+178*k,116+17*k,angle=-18*k)
 elif name=="city":
  show("moon",793,293+68*smooth(u*1.9),314,angle=-4+9*u)
 elif name=="canopy":
  for j,(x,y) in enumerate([(217,546),(481,288),(734,407),(337,739),(605,569),(873,669),(484,800)]):
   show("pome",x,y,124,angle=4*math.sin(t*2+j),alpha=.46+.54*smooth((t-j*.11)/.34))
  line=next(s for start,s in reversed(pieces[i]) if t>=start)
  mix(out,caption(line,"fell-i",iv,62),0,1661)
 elif name=="herbal":
  for j,n in enumerate(("fig","bunch","pome")):
   k=smooth((t-[0,1.14,2.1][j])/.38)
   show(n,835 if j==1 else 243,641+j*409,247+25*k,angle=-7 if j==1 else 6,alpha=.44+.56*k)
 elif name=="capital":
  show("seraph",467,516+8*math.sin(t*2),335+16*smooth(u))
 elif name=="registers_gift":
  k=smooth(t/1.26)
  show("purse-red",496+k*345,641-164*math.sin(math.pi*k)+74*k,137-49*k,angle=-57*k,alpha=1-smooth((k-.84)/.16))
  for j,n in enumerate("ADE"):
   a=smooth((t-.3-.54*j)/.55)
   show("ball",238+j*302,1404,200,alpha=1-a)
   show("med"+n,238+j*302,1404,276,alpha=a)
 elif name=="margin_isaiah":
  show("seraph",826,373+16*math.sin(1.9*t),354,flip=True)
 return frames.apply(out,edge)
