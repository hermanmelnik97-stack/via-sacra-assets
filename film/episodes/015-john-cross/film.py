from pages import layout
from design import *
from multiprocessing import Pool
titles=['The dark night of the soul','Imprisoned by his own','John of the Cross','The Carmelite reform','Toledo, 1577',
 'A prison in Toledo','Poems in the dark','The Canticle','August 1578','The dark night',
 'A deeper journey','How to recognize him','His feast','Send them his story']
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
 if skyk in ('dusky','room'):f=np.array(Image.open('art/'+skyk+'.png').convert('RGB'))[:1420].copy()
 else:
  f=sky(skyk).copy()
  g=ground(gk,hz);f[hz-40:]=g[hz-40:]
 place(f,far)
 if hazecol:haze(f,0,hz+40,hazecol,.16)
 place(f,mid)
 return f

LOC['night']=('night','night',940,
 [('hill-cypresses-2',270,970,300),('mountain-blue-banded',800,975,330)],
 [('fir-3',70,1080,520),('fir-2',990,1080,500),('rocks-round',600,1085,120)],(40,50,90))
LOC['monastery']=('night','night',930,
 [('mountain-blue-banded',250,960,300),('hill-cypresses-2',860,965,280)],
 [('church-romanesque',540,1020,420),('wall-small',200,1050,200),('wall-small',880,1050,200),('cypress',60,1070,400),('cypress',1020,1070,380)],(40,50,90))
LOC['spain']=('day','desert',930,
 [('mesa-low',190,960,230),('mountain-green-snow',600,955,330),('desert-crags',950,965,280)],
 [('house-cluster',130,1020,300),('church-tower',400,1010,400),('house-stone',700,1030,260),('olive',890,1060,360),('cypress',1040,1060,380),('olive-2',280,1075,300)],(230,215,190))
LOC['toledo']=('night','desert',950,
 [('dunes',200,975,200),('mesa-low',900,975,220)],
 [('castle-on-rock',540,1050,620),('river-banks',540,1085,170),('cypress-slim',90,1080,360),('cypress-slim',1000,1080,340)],(50,60,110))
LOC['escape']=('night','night',950,
 [('hill-cypresses-2',830,975,280)],
 [('tower-square',210,1080,720),('wall-small',480,1080,240),('fir-2',1010,1080,460)],(40,50,90))
LOC['cell']=('dusky',None,1040,
 [('window-barred',540,520,300),('dungeon-door',190,1040,560),('stool',880,1040,140)],
 [('shackles',960,640,170),('straw' if False else 'rocks-round',820,1050,60)],None)
LOC['dawn']=('dawn','meadow',930,
 [('mountain-snow-blue',200,960,360),('hill-green',600,965,260),('mountain-snow-blue-2',940,960,380)],
 [('path-to-light',540,1080,300),('cypress',80,1070,400),('olive',990,1070,360),('sheep',780,1085,90)],(240,220,195))

def camera(img,z,pan=0):
 m=np.float32([[z,0,540-540*z+pan],[0,z,800-800*z]])
 return cv2.warpAffine(img,m,(W,1420),borderMode=cv2.BORDER_REFLECT)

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
 def stars(k=0):
  for j,(x,y) in enumerate([(150,180),(330,300),(620,150),(900,230),(780,380),(240,460)]):sparkle(x,y,22+8*(j%2),j*1.3+k)
 def clouds(y=250):
  P('cloud',220+16*t,y,120,g=.4);P('cloud',860-12*t,y-90,130,g=.4)
 def codex(left,right):
  P('codex',540,720,700)
  for j,(s,size,c,face) in enumerate(left):tx(s,312,505+j*105,size,c,face,330)
  for j,(s,size,c,face) in enumerate(right):tx(s,768,505+j*105,size,c,face,330)
 f[:1420]=0
 if i==0:
  scene('night');P('moon',820,280,200,g=.3);stars()
  fig('J',300+120*v,1350,800)
  near([('thorn-bush',990,1385,200,{'sway':2}),('grass',90,1385,140)])
 elif i==1:
  scene('cell')
  fig('M2',190,1340,740);fig('M1',400,1350,760)
  fig('JW',780,1360,700,True)
  P('candle',990,1290,150,2*sn(t*5))
 elif i==2:
  scene('spain');clouds()
  fig('JC',540,1385,1040)
  near([('flowers-white',120,1385,100),('lily',980,1385,240,{'sway':2})])
 elif i==3:
  scene('spain');clouds(220)
  fig('J',330,1350,800);fig('T',760,1355,770,True)
  near([('flowers-blue',540,1390,110),('rose-bush',1010,1385,200,{'sway':2})])
 elif i==4:
  scene('monastery');P('moon',880,220,150,g=.3)
  k=smooth(u*1.4)
  fig('M1',160,1340,700);fig('M2',360-30*k,1345,720)
  fig('J',620+40*k,1350,760,True);fig('M3',910,1340,700,True)
 elif i==5:
  pan=-40+80*v
  scene('toledo');P('moon',860,230,160,g=.3);stars()
  fig('M2',220,1360,760);fig('J',780,1365,760,True)
 elif i==6:
  scene('cell')
  fig('JW',470,1370,880)
  P('book-open',780,1250,170);P('candle',920,1240,170,2*sn(t*5))
  k=.55+.45*sn(t*1.5)
  P('star',540,500,70*k,0,k)
 elif i==7:
  f[:1420]=bg_leaf()
  codex([('Cántico',62,red,'uncial'),('Espiritual',56,red,'uncial'),('Where have you',42,ink,'fell-i'),('hidden yourself?',42,ink,'fell-i')],
        [('The',52,ink,'fell'),('Spiritual',60,red,'uncial'),('Canticle',60,red,'uncial'),('Toledo, 1578',40,ink,'fell-i')])
  P('quill',935-150*v,1150-120*v,300,11*sn(t*3));P('inkwell',220,1160,200)
 elif i==8:
  scene('escape');P('moon',840,240,170,g=.3);stars(2)
  fig('J',420+330*v,1360,780,True)
 elif i==9:
  scene('night');P('moon',540,260,190,g=.3);stars(1)
  fig('JW',540,1370,860)
  near([('book-open',860,1360,160),('grass',90,1385,140)])
 elif i==10:
  scene('night')
  d=camera(backdrop('dawn'),z)
  f[:1420,540:]=d[:,540:]
  cv2.line(f,(540,0),(540,1420),gold,6)
  P('moon',260,280,150,g=.3);P('sun-face',820,300,220*smooth(t/1.2),6*sn(t),g=.3)
  fig('J',260+460*smooth(u*1.1),1360,800,True)
 elif i==11:
  scene('spain')
  fig('JB',250,1385,860);P('crucifix',540,1000,560);fig('J',890,1385,860,True)
 elif i==12:
  f[:1420]=bg_lap()
  roundel(540,620,820)
  tx('14',540,580,300,red,'uncial',600)
  tx('December',540,830,90,ink,'fell-i',500)
  sparkle(780,380,50)
 elif i==13:
  scene('dawn');clouds(220)
  fig('JC',540,1385,1060)
  sparkle(820,280,46);sparkle(270,360,36,1.5)
 j=max(k for k,(ss,_) in enumerate(pieces[i]) if ss==0 or now>=ss+.04)
 f[1420:]=np.vstack((f[1170:1420][::-1],f[1170:1420]))
 f=layout(f,i,titles[i],pieces[i][j][1],u)
 lib.glint(f.ctypes.data,W,1371,((t+i*1.7)%4.8)/4.8*1920-654)
 last=len(nf)-1
 if i==last:f=cv2.convertScaleAbs(f,alpha=1-.96*smooth((now-nf[i]/24+.58)/.55))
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
