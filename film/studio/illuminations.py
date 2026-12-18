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



import cairosvg,io
def ornament(s,seed):
 data=cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920"><g stroke-linecap="round" stroke-linejoin="round">{s}</g></svg>'.encode(),scale=1.5)
 im=Image.open(io.BytesIO(data)).convert('RGBA').resize((1080,1920),Image.Resampling.LANCZOS)
 ar=paper.roughen(np.array(im),np.random.default_rng(seed),1.2,9)
 ar[:,:,:3]=tex.pigment(ar[:,:,:3],seed,.31)
 f.alpha_composite(Image.fromarray(ar))
def rose(x,y,r,c):
 return f'<g transform="translate({x} {y}) scale({r/32})" stroke="#43221e" stroke-width="2">'+''.join(f'<path fill="{c}" transform="rotate({a})" d="M0 0 Q-20 -24 0 -31 Q20 -24 0 0Z"/>' for a in range(0,360,60))+'<circle r="10" fill="#ffce6a"/><circle r="4" fill="#682f22"/></g>'
def leaf(x,y,a,z,c):
 return f'<g transform="translate({x} {y}) rotate({a}) scale({z})"><path fill="{c}" stroke="#3b241d" stroke-width="3" d="M0 0 Q-7 -26 -30 -42 Q-59 -67 -31 -84 Q-39 -64 -19 -61 Q-27 -90 2 -104 Q-3 -84 17 -71 Q36 -57 19 -38 Q13 -61 5 -51 Q-11 -46 0 0Z"/><path fill="none" stroke="#edc574" stroke-width="2.8" d="M0 0 Q-11 -36 -13 -50 Q-14 -64 -6 -76 M-12 -43 Q-30 -51 -35 -64"/></g>'
def tracery():
 s=''
 for side in [0,1]:
  s+=f'<g transform="translate({1080*side} 0) scale({1-2*side} 1)">'
  for w,c in [(10,'#542c22'),(6,'#ffd77b')]:
   s+=f'<path d="M76 85 Q194 77 165 192 C119 305 31 297 108 423 C189 557 345 400 399 520" stroke="{c}" stroke-width="{w}" fill="none"/>'
  for x,y,a,z,c in [(94,105,143,.69,'#1d5482'),(156,169,32,.74,'#b53828'),(102,274,0,.65,'#356449'),(96,391,48,.85,'#1e5187'),(145,455,96,.82,'#a6362a'),(206,477,42,.61,'#345842'),(291,462,83,.71,'#215588'),(364,481,143,.53,'#426639')]:
   s+=leaf(x,y,a,z,c)
  for x,y,r in [(102,297,28),(214,477,24),(351,486,19)]:s+=rose(x,y,r,'#c64430')
  s+='</g>'
 return s
def field(k):
 init('gold' if k==4 else jade)
 s=''
 for i in range(-1,11):
  for j in range(-1,16):
   x=128*i+64*(j%2);y=132*j
   c='#824925' if k==4 else '#9ac49c'
   s+=f'<g opacity="{.31 if k==4 else .18}" stroke="{c}" fill="none" stroke-width="2.5"><path d="M{x} {y} q0 43 32 66t32 66M{x} {y} q0 43 -32 66t-32 66"/>'
   s+=f'<g transform="translate({x+64} {y})"><path fill="{c}" d="M0 -27 Q-13 -13 0 6 Q-21 -23 -24 1 Q-8 -7 0 17 Q8 -7 24 1 Q21 -23 0 6Q13 -13 0 -27Z"/><circle cy="25" r="3"/></g></g>'
 ornament(s,14)
def sisters():
 field(4)
 ornament(tracery(),7)
 txt('Three sisters',224,103,blue,w=712);txt('An old legend',351,67,red,face='fell-i')
 for j,(n,x,y,c) in enumerate([('A',235,821,blue),('D',540,718,wine),('E',845,821,jade)]):
  for o,col in [(12,ink),(7,red),(3,iv),(0,c)]:
   r=146+o
   d.ellipse((x-r,y-r,x+r,y+r),col);d.rectangle((x-r,y,x+r,1490+o),col)
  for a in np.linspace(math.pi,2*math.pi,19):
   u=x+132*math.cos(a);v=y+132*math.sin(a);d.ellipse((u-4,v-4,u+4,v+4),gold)
  for q in range(5):
   for r in range(9):star(d,x-104+52*q,y+41+r*71,8,(222,175,87),c,4)
  put(n,x,1442,769 if j==1 else 697,j==2,True)
  put('ball',x,y-220,96)
 box(68,1476,1012,1736,blue);txt('A chance to start',1561,69,iv,face='fell');txt('a new life',1653,73,honey,face='fell-i')
 for x in (154,926):ornament(rose(x,1606,38,'#c44732'),12)
 ft(c=ink)
def caritas():
 field(6)
 s=''
 for j in (0,1):
  for k in (0,1):
   s+=f'<g transform="translate({1080*j} {1796*k}) scale({1-2*j} {1-2*k})">'
   for w,c in [(10,'#36261c'),(6,'#ecb653')]:
    s+=f'<path fill="none" stroke="{c}" stroke-width="{w}" d="M95 824 Q57 595 244 535 C445 436 254 290 146 417 Q33 544 199 549 Q246 542 233 484"/>'
   for x,y,a,z,c in [(125,700,-5,1.1,'#b94c38'),(175,585,83,.93,'#31639d'),(247,532,65,.78,'#b44637'),(269,388,75,.93,'#2a619a'),(145,417,-37,.8,'#be4d3e'),(116,493,9,.76,'#457c62'),(195,544,-34,.54,'#2b649a')]:s+=leaf(x,y,a,z,c)
   s+=rose(223,485,36,'#cf4531')+rose(142,614,23,'#f3d9a1')+'</g>'
 ornament(s,27)
 txt('Divine love',194,114,honey)
 line(308,c=gold)
 for r,c in [(264,ink),(258,gold),(247,red),(228,gold),(222,ink),(216,blue)]:
  for x,y in [(540,666),(769,898),(540,1130),(311,898)]:d.ellipse((x-r,y-r,x+r,y+r),c)
  d.rectangle((303,664,775,1132),c)
 for j in range(72):
  a=j*math.pi/36
  r=338+54*math.cos(4*a)+13*(j%2)
  d.line([(540+v*math.sin(a),898+v*math.cos(a)) for v in (90,r)],fill=(152,125,83) if j%2 else (219,171,83),width=2 if j%2 else 4)
 for x,y in [(540,666),(769,898),(540,1130),(311,898)]:
  for a in np.linspace(0,math.tau,56,endpoint=False):
   u=x+237*math.sin(a);v=y+237*math.cos(a)
   if min(math.hypot(u-i,v-j) for i,j in [(540,666),(769,898),(540,1130),(311,898)])>229:d.ellipse((u-4,v-4,u+4,v+4),iv)
 put('caritas',540,911,529)
 for x,y in [(540,492),(909,908),(540,1300),(162,908)]:star(d,x,y,48,iv)
 for x in (189,891):put('seraph',x,1486,211,x>540)
 txt('The fire of',1505,68,iv,face='fell-i');txt('the Seraphim',1655,92,honey);ft(c=iv)

# Static paint is cached within each renderer process. Moving figures stay upright.
TEMPLATES = {fn.__name__: fn for fn in
             (diagonal, wheel, city, sisters, canopy, caritas, capital, herbal, registers_gift, margin_isaiah)}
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
