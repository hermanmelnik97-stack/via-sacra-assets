from pages import layout
from design import *
from multiprocessing import Pool
titles=['The first people','Cain and Abel','The first murder','The Book of Genesis','Cain’s wife','Genesis 5',
 'Seth','Eight centuries','Eight hundred','Nine hundred and thirty','And Eve?','Sons and daughters',
 'New generations','A whole people','A close relative','Cain’s fear','The first city','Not from nowhere',
 'One great family','Nine hundred and thirty','Coming next']
sn=math.sin;pi=math.pi

# ------------------------------------------------------------------ assets
@cache(96)
def asset(n):
 if n.startswith('@'):im=Image.open('cast/'+n[1:]+'.png')
 elif n.startswith('#'):im=Image.open('src/kit/heads/'+n[1:]+'.png')
 elif os.path.isfile('art/'+n+'.png'):im=Image.open('art/'+n+'.png')
 else:
  im=prop(n)
  if im.height<420:
   from PIL import ImageFilter
   im=im.resize((im.width*3,im.height*3),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3,percent=135,threshold=5))
 return np.array(im.convert('RGBA'))
@cache(96)
def meta(n):return json.load(open('cast/'+n+'.json'))
def stampimg(f,img,x,y,height,ax=.5,ay=.5,angle=0,a=1,flip=False):
 if height<2 or a<=0:return
 h,w=img.shape[:2];s=height/h
 m=cv2.getRotationMatrix2D((0.,0.),angle,s)
 if flip:m[:,0]*=-1
 c,d=m[0,0],m[0,1];e,g=m[1,0],m[1,1]
 x-=w*ax*c+h*ay*d;y-=w*ax*e+h*ay*g
 x1=max(0,math.floor(x+min(0,w*c)+min(0,h*d)));x2=min(f.shape[1],math.ceil(x+max(0,w*c)+max(0,h*d)))
 y1=max(0,math.floor(y+min(0,w*e)+min(0,h*g)));y2=min(f.shape[0],math.ceil(y+max(0,w*e)+max(0,h*g)))
 if x1>=x2 or y1>=y2:return
 m[0,2]=x-x1;m[1,2]=y-y1
 p=cv2.warpAffine(img,m,(x2-x1,y2-y1),flags=cv2.INTER_LINEAR)
 mix(f,p,x1,y1,a)
@cache(45)
def textpic(s,size,c,face,wd,sw):
 im=Image.new('RGBA',(wd+30,int(size*2.2)));label(ImageDraw.Draw(im),(im.width//2,im.height//2),s,size,c,face,wd,sw)
 return np.array(im)

# ------------------------------------------------------------------ grounds: every location is layered (far, middle, near)
@cache(4)
def sky(kind):
 if kind=='day':a=tex.sky(W,1420,71,1200,6,0)
 elif kind=='dawn':a=tex.sky(W,1420,12,1200,4,0)
 elif kind=='dusk':a=tex.sky(W,1420,21,1200,60,0)
 else:a=tex.sky(W,1420,5,1200,130,0)
 return a
@cache(4)
def ground(kind,hz):
 g=tex.land(W,1420,hz,{'night':'grass','desert':'meadow'}.get(kind,'meadow'),131)
 if kind=='desert':g=cv2.addWeighted(g,.55,np.full_like(g,(214,170,104)),.45,0)
 if kind=='night':g=cv2.addWeighted(g,.6,np.full_like(g,(32,40,66)),.4,0)
 return g
def haze(f,y0,y1,col,a):
 band=f[y0:y1].astype(np.float32);band=band*(1-a)+np.array(col,np.float32)*a;f[y0:y1]=band.astype(np.uint8)
LOC={}
def place(f,items):
 for n,x,y,h,*o in items:
  kw=o[0] if o else {}
  stampimg(f,asset(n),x,y,h,.5,kw.get('ay',1),kw.get('rot',0),kw.get('a',1),kw.get('flip',False))
@cache(14)
def backdrop(key):
 """static far and middle layers, painted once per location"""
 skyk,gk,hz,far,mid,hazecol=LOC[key]
 f=sky(skyk).copy()
 g=ground(gk,hz);f[hz-40:]=g[hz-40:]
 place(f,far)
 if hazecol:haze(f,0,hz+40,hazecol,.16)
 place(f,mid)
 return f
LOC['world']=('dawn','meadow',930,
 [('mountain-snow-blue',190,960,430),('peaks-blue',540,950,380),('mountain-snow-blue-2',900,965,450)],
 [('hill-trees',130,1010,300),('river-banks',560,1060,230),('hill-green',930,1010,280),('palm',820,1040,430),('tree-broad',255,1050,420),
  ('stag',690,1060,170),('lion',395,1070,150),('sheep',960,1085,110)],(235,215,190))
LOC['home']=('day','meadow',930,
 [('hill-fields',200,960,300),('mountain-green-path',620,955,360),('hill-ploughed',940,965,280)],
 [('olive',90,1060,380),('hut-thatched',300,1040,330),('house-stone',760,1030,300),('well',560,1060,160),('tree-fruit',990,1060,400),
  ('wheat',440,1080,140),('ox-blue',640,1085,130),('sheep-2',880,1095,100)],(210,225,235))
LOC['altars']=('dusk','meadow',940,
 [('mountain-red-double',300,970,360),('hill-red',830,975,300)],
 [('tree-bare-gnarled',110,1050,420),('dolmen',420,1080,200),('dolmen',800,1080,200),('thorn-bush',980,1080,180),('wheat-sheaf',350,1085,90)],(180,110,110))
LOC['nod']=('night','desert',960,
 [('desert-crags',210,985,330),('mesa-low',650,985,220),('dunes',930,990,240)],
 [('palm-2',110,1080,460),('camel',820,1065,190),('palm',960,1090,400),('rock-boulder',520,1090,120)],(60,70,120))
LOC['village']=('day','meadow',920,
 [('mountain-snow-blue-3',220,950,330),('hill-cypresses',560,950,300),('mountain-blue-banded',930,955,330)],
 [('house-cluster',170,1030,330),('tower-house',420,1010,380),('house-stone-2',640,1030,300),('hut-thatched',870,1040,280),
  ('river-banks-path',540,1085,170),('cypress',30,1060,380),('fir',1050,1060,380)],(215,225,235))
LOC['town']=('day','meadow',900,
 [('mountain-green-snow',540,935,360),('hill-terraced',140,950,260),('hill-fields',940,955,260)],
 [('house-cluster',130,990,300),('house-stone',360,980,250),('tower-square',560,960,360),('house-simple',750,985,240),('hut-thatched',950,995,240),
  ('house-gabled',250,1040,270),('house-stone-2',820,1045,280),('well',560,1070,150),('olive-2',1030,1080,330),('cypress-slim',60,1080,330)],(215,225,235))
LOC['night']=('night','night',940,
 [('hill-cypresses-2',270,970,300),('mountain-blue-banded',800,975,330)],
 [('fir-3',70,1080,520),('fir-2',990,1080,500),('rocks-round',600,1085,120),('wolf-grey',820,1085,130)],(40,50,90))
LOC['city']=('dawn','meadow',930,
 [('mountain-snow-blue',780,960,360),('hill-green-2',220,965,260)],
 [('wall-gate',540,1040,420),('tower-square',190,1040,520),('ruin-wall',860,1060,260),('ladder',930,1050,300,{'rot':-8}),('boulders',700,1090,110)],(220,215,210))
LOC['tree']=('day','meadow',1040,
 [('hill-green',180,1060,220),('hill-trees',900,1060,240)],[],(210,225,235))

def camera(img,z,pan=0):
 m=np.float32([[z,0,540-540*z+pan],[0,z,800-800*z]])
 return cv2.warpAffine(img,m,(W,1420),borderMode=cv2.BORDER_REFLECT)

# ------------------------------------------------------------------ paint
def paint(i,t):
 now=t;u=t/(nf[i]/24);v=smooth(u)
 z=1+(.06*v if i%2==0 else .06*(1-v));pan=0
 f=np.empty((H,W,3),np.uint8)
 def P(n,x,y,h,rot=0,a=1,flip=False,anchor=.5,g=1):
  zoom=1+(z-1)*g
  stampimg(f,asset(n),540+(x-540)*zoom+pan*g,800+(y-800)*zoom,h*zoom,.5,anchor,rot,a,flip)
 def tx(s,x,y,size,c=iv,font='uncial',w=860,a=1):
  img=textpic(s,size,c,font,w,2 if c==iv else 0);mix(f,img,x-img.shape[1]/2,y-img.shape[0]/2,a)
 def fig(n,x,feet,h,flip=False,a=1,shadow=True,rot=0):
  image=asset('@'+n);info=meta(n);fx,fy=info['feet'];sh,sw=image.shape[:2];s=h/fy
  X=540+(x-540)*z+pan;Y=800+(feet-800)*z
  if shadow and Y<1400 and a>.02:cv2.ellipse(f,(int(X),int(Y)),(int(h*z*.17),int(h*.017)),0,0,360,(62,44,36),-1,cv2.LINE_AA)
  stampimg(f,image,X,Y,sh*s*z,fx/sw,fy/sh,rot,a,flip)
 def sparkle(x,y,r,delay=0):
  q=.5+.5*sn(t*4+delay)
  if q<.1:return
  x=int(540+(x-540)*z+pan);y=int(800+(y-800)*z);r=int(r*q)
  pts=np.array([(x-r,y),(x-3,y-3),(x,y-r),(x+3,y-3),(x+r,y),(x+3,y+3),(x,y+r),(x-3,y+3)],np.int32)
  cv2.fillPoly(f,[pts],(255,244,190),cv2.LINE_AA)
 def roundel(x,y,r,a=1):P('round',x,y,r,0,a)
 def scene(key):f[:1420]=camera(backdrop(key),z,pan)
 def near(items):
  for n,x,y,h,*o in items:
   kw=o[0] if o else {};P(n,x,y,h,kw.get('rot',0)+kw.get('sway',0)*sn(t*1.3+x),kw.get('a',1),kw.get('flip',False),1)
 def flowers(xs=((70,'rose-bush',230),(1005,'lily',250),(200,'flowers-white',100),(880,'flowers-blue',115))):
  near([(n,x,1385,h,{'sway':2.4}) for x,n,h in xs])
 def birds(y=300,k=0):
  for j in range(3):P('bird-flying-dark',(120+330*j+60*t+k)%1180-50,y+40*sn(t*2+j)+60*j,70,8*sn(t*3+j),g=.3)
 def clouds(y=250):
  P('cloud',220+16*t,y,120,g=.4);P('cloud',860-12*t,y-90,130,g=.4)
 def codex(left,right):
  P('codex',540,720,700)
  for j,(s,size,c,face) in enumerate(left):tx(s,312,505+j*105,size,c,face,330)
  for j,(s,size,c,face) in enumerate(right):tx(s,768,505+j*105,size,c,face,330)
 f[:1420]=0
 if i==0:
  scene('world');clouds(220);birds(330)
  fig('M',345,1330,760);fig('E',735,1335,740,True)
  P('sun-face',540,300,240*smooth(t/1.2),6*sn(t),g=.3)
  flowers()
 elif i==1:
  scene('home');clouds()
  fig('M',190,1320,700);fig('E',900,1325,690,True)
  fig('L',430,1345,600);fig('V',660,1345,610,True)
  near([('lamb',780,1360,120)])
 elif i==2:
  scene('altars')
  k=smooth(t/2.2)
  P('smoke-pale',420,860-20*t,340,4*sn(t),.9)
  P('smoke-dark',800,960,170,0,.85)
  fig('V',500,1170,600,rot=84,shadow=False)
  P('shepherd-crook',190,1335,190,70)
  fig('C',700+200*k,1345,760,True)
  flowers(((70,'thorn-bush',200),(1005,'grass',120)))
 elif i==3:
  f[:1420]=bg_leaf()
  codex([('Genesis',70,red,'uncial'),('4:16',60,ink,'fell'),('Cain went out',46,ink,'fell-i'),('to the land of Nod',46,ink,'fell-i')],
        [('4:17',60,ink,'fell'),('Cain knew',52,ink,'fell-i'),('his wife',74,red,'fell-i')])
  if t>2.0:P('round',770,860,170*smooth((t-2)/.5),0,smooth((t-2)/.5))
  P('quill',935-150*v,1150-120*v,300,11*sn(t*3));P('inkwell',220,1160,200)
 elif i==4:
  scene('nod');P('moon',840,260,180,g=.3)
  fig('C',300,1335,780);fig('K',610,1345,730,True)
  k=smooth((t-.55)/.45)
  roundel(820,640,330*k,k);tx('?',820,620,220*max(k,.01),red,'uncial',300,k)
  near([('flowers-white',980,1385,90)])
 elif i==5:
  f[:1420]=bg_leaf()
  codex([('Genesis',70,red,'uncial'),('5:1',60,ink,'fell'),('The book of',46,ink,'fell-i'),('the generations',46,ink,'fell-i'),('of Adam',52,ink,'fell-i')],
        [('5:3',60,ink,'fell'),('Seth',96,red,'uncial')])
  P('quill',940,1080,300,11*sn(t*3))
 elif i==6:
  scene('home');clouds()
  fig('M',290,1330,720);fig('E',790,1335,700,True)
  fig('S',545,1350,400)
  near([('hen',150,1375,90),('dove',540+200*sn(t*.7),330+40*sn(t*2),110)])
  flowers()
 elif i==7:
  scene('home')
  a=(t*1.6)%2;day=a<1;p=a%1
  P('sun-face' if day else 'moon',100+880*p,520-300*sn(pi*p),170,0,1,False,.5,.3)
  k=smooth(u)
  P('tree-sapling',870,1250,220*(1-k),anchor=1);P('tree-broad',870,1250,520*k+40,anchor=1)
  fig('M',380,1340,700*(1-k*.0),a=1-k);fig('O',380,1340,700,a=k)
 elif i==8:
  f[:1420]=bg_lap()
  roundel(540,620,820)
  tx('800',540,600,300,red,'uncial',600)
  tx('years',540,840,90,ink,'fell-i',400)
  sparkle(780,380,50)
 elif i==9:
  scene('village');clouds();birds(300)
  fig('T',120,1290,560);fig('G1',950,1295,560,True)
  fig('O',540,1350,820)
  tx('930',540,250,190,gold,'uncial',600,smooth((t-2.1)/.6))
 elif i==10:
  scene('home')
  f[:1420,540:]=camera(backdrop('nod'),z)[:,540:]
  cv2.line(f,(540,0),(540,1420),gold,6)
  fig('O',270,1170,760);fig('E',810,1170,740,True)
  tx('930',270,330,140,gold,'uncial',420);roundel(810,370,260);tx('?',810,355,170,red,'uncial',200)
 elif i==11:
  scene('village');clouds()
  for n,x,y,h,fl in [('U',110,1270,560,0),('J',300,1285,560,0),('M',450,1330,700,0),('E',650,1335,690,1),('T',840,1285,560,1),('G1',985,1270,540,1)]:
   fig(n,x,y,h,bool(fl))
  for n,x,y,h in [('X',330,1385,330),('S',560,1395,340),('Z',780,1390,330)]:fig(n,x,y,h)
 elif i==12:
  scene('village')
  groups=[[('M',150,600,0),('E',280,590,1)],[('T',475,600,0),('J',600,580,1),('X',540,330,0)],[('U',810,600,0),('G1',935,580,1),('Z',880,320,0)]]
  for g,grp in enumerate(groups):
   k=smooth((t-g*1.6)/.5)
   for n,x,h,fl in grp:fig(n,x,1380,h*1.45,bool(fl),a=k if g else 1)
 elif i==13:
  pan=-60+120*v
  scene('town');clouds(200);birds(260)
  crowd=[('U',95,1250,500,0),('J',250,1265,520,0),('G1',840,1260,510,1),('T',990,1250,500,1),
         ('M',380,1330,660,0),('E',700,1335,650,1),('X',540,1390,330,0),('Z',170,1395,320,0),('S',905,1395,330,1)]
  for n,x,y,h,fl in crowd:fig(n,x,y,h,bool(fl))
  near([('sheep',620,1290,90),('goat-white',450,1295,90)])
 elif i==14:
  scene('village')
  for n,x,fl in [('K',308,0),('J',540,0),('G1',784,1)]:fig(n,x,1385,1010,bool(fl))
 elif i==15:
  scene('night');P('moon',830,250,170,g=.3)
  for j,x in enumerate([700,800]):
   P('torch',x,880,120,6*sn(t*5+j),.9,g=.5);P('flame-small',x-6,825,60,0,.8,g=.5)
  fig('C',360+40*v,1345,800)
  near([('thorn-bush',990,1385,200),('grass',80,1385,140)])
 elif i==16:
  scene('city')
  fig('C',300,1345,760);fig('U',760,1345,690,True)
  near([('wheelbarrow' if False else 'boulders',560,1385,110),('spade',940,1385,220,{'rot':12})])
 elif i==17:
  scene('nod');P('moon',220,260,160,g=.3);P('star',870,330,70,g=.3)
  fig('K',540,1385,1000)
  near([('lily',150,1385,260,{'sway':2}),('flowers-blue',940,1385,130)])
 elif i==18:
  scene('tree')
  P('eden',540,640,1220)
  heads=['child-03','child-07','child-05','w-10','m-young-10','w-04','m-mix-05','w-12','child-10','m-young-07','w-07','m-young-06']
  spots=[(330,250),(540,190),(750,250),(210,420),(420,380),(660,380),(870,420),(300,600),(540,560),(780,600),(420,760),(660,760)]
  for j,((x,y),h) in enumerate(zip(spots,heads)):
   k=smooth((t-.18*j)/.35)
   if k<=0:continue
   roundel(x,y,150*k,k);P('#'+h,x,y+4,104*k,0,k)
  fig('M',300,1385,560);fig('E',780,1385,550,True)
 elif i==19:
  scene('village')
  fig('O',540,1385,1030)
  tx('930',540,300,230,gold,'uncial',700,smooth(t/.5))
  sparkle(800,250,46);sparkle(290,330,36,1.5)
 elif i==20:
  scene('town')
  for j,(n,x) in enumerate([('R1',150),('Q1',350),('O',540),('P1',730),('F',930)]):
   k=smooth((t-.12*j)/.3+.7);fig(n,x,1360,690 if n=='O' else 640,j>2,a=k)
  P('sun-face',540,330,200,6*sn(t),g=.3)
 j=max(k for k,(ss,_) in enumerate(pieces[i]) if ss==0 or now>=ss+.04)
 f[1420:]=np.vstack((f[1170:1420][::-1],f[1170:1420]))
 f=layout(f,i,titles[i],pieces[i][j][1],u)
 lib.glint(f.ctypes.data,W,1371,((t+i*1.7)%4.8)/4.8*1920-654)
 if i==20:f=cv2.convertScaleAbs(f,alpha=1-.96*smooth((now-nf[i]/24+.58)/.55))
 return f
@cache(1)
def bg_leaf():return np.array(Image.open('art/leaf.png').convert('RGB'))
@cache(1)
def bg_lap():return np.array(Image.open('art/vellum.png').convert('RGB'))[:1420]
def still(i):
 for j,t in enumerate([.76,nf[i]/24*.58,nf[i]/24-.87]):
  f=paint(i,t);cv2.imwrite('still/%02d-%d.jpg'%(i,j),cv2.resize(f,(324,576),interpolation=cv2.INTER_AREA)[:,:,::-1])
def render(i):
 proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','24','-i','-','-filter_threads','1','-c:v','libx264','-threads','2','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','seg/s%02d.mp4'%i],stdin=subprocess.PIPE)
 for j in range(nf[i]):proc.stdin.write(paint(i,j/24))
 proc.stdin.close();status=proc.wait()
 if status:raise RuntimeError(f'ffmpeg failed on shot {i}: {status}')
 print('Rendered',i,flush=True)
if __name__=='__main__':
 mode=sys.argv[1];fn={'still':still,'all':render}[mode]
 ids=list(map(int,sys.argv[2:])) or range(len(nf))
 with Pool(int(os.environ.get('WORKERS',2))) as pool:pool.map(fn,ids,chunksize=1)
