from pages import sequence
from book import finish,draw_page,B
from design import *
from multiprocessing import Pool
titles=['Seraphim','Seraphim','Six wings','The nine orders','Isaiah’s vision','Isaiah’s vision','Three pairs','The temple shakes','Isaiah','A burning coal','The prophet','The prophet','The name','Reverence','Divine love','Closest to God','The earthly realm','The Cherubim','Via Sacra']
@cache(8)
def ground(n):
 if n==16:return tex.land(W,H,1180,'grass',5)
 if n==17:return tex.land(W,H,1260,'meadow',131)
 if n==11:return tex.gold_leaf(W,H,39,57)
 return tex.sky(W,H,n,2140,stars=117,clouds=0)
@cache(64)
def asset(n):
 if n.startswith('@'):im=Image.open('cast/'+n[1:]+'.png')
 elif os.path.isfile('art/'+n+'.png'):im=Image.open('art/'+n+'.png')
 else:
  im=prop(n)
  if im.height<420:
   from PIL import ImageFilter
   im=im.resize((im.width*3,im.height*3),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3,percent=135,threshold=5))
 return np.array(im.convert('RGBA'))
@cache(9)
def bg(n):return np.array(Image.open('art/'+n+'.png').convert('RGB'))
@cache(64)
def meta(n):return json.load(open('cast/'+n+'.json'))
@cache(45)
def textpic(s,size,c,face,wd,sw):
 im=Image.new('RGBA',(wd+30,size*2));label(ImageDraw.Draw(im),(im.width//2,im.height//2),s,size,c,face,wd,sw)
 return np.array(im)
@cache(45)
def caption(i,j):
 im=Image.new('RGBA',(1080,356));d=ImageDraw.Draw(im)
 label(d,(540,66),titles[i],58,red,'uncial',830)
 for x in (134,946):star(d,x,66,14,red)
 d.line((404,128,676,128),fill=(156,103,34),width=2);star(d,540,128,11,red)
 lines=pieces[i][j][1].split('/')
 for k,s in enumerate(lines):label(d,(540,232+(k-(len(lines)-1)/2)*79),s,70,ink,'fell',864)
 return np.array(im)
def stampimg(f,img,x,y,height,ax=.5,ay=.5,angle=0,a=1,flip=False):
 if height<2 or a<=0:return
 h,w=img.shape[:2];s=height/h
 m=cv2.getRotationMatrix2D((0.,0.),angle,s)
 if flip:m[:,0]*=-1
 c,d=m[0,0],m[0,1];e,g=m[1,0],m[1,1]
 x-=w*ax*c+h*ay*d;y-=w*ax*e+h*ay*g
 x1=max(0,math.floor(x+min(0,w*c)+min(0,h*d)));x2=min(1080,math.ceil(x+max(0,w*c)+max(0,h*d)))
 y1=max(0,math.floor(y+min(0,w*e)+min(0,h*g)));y2=min(1920,math.ceil(y+max(0,w*e)+max(0,h*g)))
 if x1>=x2 or y1>=y2:return
 m[0,2]=x-x1;m[1,2]=y-y1
 p=cv2.warpAffine(img,m,(x2-x1,y2-y1),flags=cv2.INTER_LINEAR)
 mix(f,p,x1,y1,a)
def paint(i,t):
 now=t; u=t/(nf[i]/24);v=smooth(u);sn=math.sin;pi=math.pi
 t=now/ratio[i]
 pan=0
 page=sequence[i][0]!='full'
 b=16 if i==16 else 17 if i in (17,18) else 3 if i<4 else 20 if i in (4,5,7,8) else 24
 f=draw_page(i,t) if page else ground(b).copy()
 z=1 if page else 1+.038*v
 if i<3:z=1+.069*(starts[i]+t)/starts[3]
 if i in (4,5):z=1+.048*(starts[i]+t-starts[4])/(starts[6]-starts[4])
 if i in (10,11):z=1+.053*(starts[i]+t-starts[10])/(starts[12]-starts[10])
 def p(n,x,y,h,rot=0,a=1,flip=False,anchor=.5,g=1):
  zoom=1+(z-1)*g
  stampimg(f,asset(n),540+(x-540)*zoom+pan*g,800+(y-800)*zoom,h*zoom,.5,anchor,rot,a,flip)
 def tx(s,x,y,size,c=iv,font='uncial',w=860,a=1):
  img=textpic(s,size,c,font,w,2 if c==iv else 0);mix(f,img,x-img.shape[1]/2,y-size,a)
 def fig(n,x,feet,h,flip=False,ang=None,a=1,shadow=True,bob=0):
  image=asset('@'+n);info=meta(n);fx,fy=info['feet'];sh,sw=image.shape[:2];s=h/fy;sg=-1 if flip else 1
  X=540+(x-540)*z+pan;Y=800+(feet-800)*z
  if shadow and Y<1380 and a>.02:
   x0=int(X);y0=int(Y);ww=int(h*z*.178);hh=int(h*.016);cv2.ellipse(f,(x0,y0),(ww,hh),0,0,360,(68,46,38),-1,cv2.LINE_AA)
  feet-=bob;Y-=bob*z
  if ang!=None:
   jx,jy=meta(n+'joint');xx=X+sg*(jx-fx)*s*z;yy=Y+(jy-fy)*s*z
   stampimg(f,asset('@'+n+'arm'),xx,yy,sh*s*z,jx/sw,jy/sh,ang*sg,a,flip)
   image=asset('@'+n+'base')
  stampimg(f,image,X,Y,sh*s*z,fx/sw,fy/sh,0,a,flip)
  hx,hy=info['hands']['B']
  if ang!=None:
   c=math.cos(ang*pi/180);d=sn(ang*pi/180);hx,hy=jx+c*(hx-jx)+d*(hy-jy),jy-d*(hx-jx)+c*(hy-jy)
  return x+sg*(hx-fx)*s,feet+(hy-fy)*s
 def sparkle(x,y,r,delay=0):
  q=.5+.5*sn(t*4+delay)
  if q<.1:return
  x=int(540+(x-540)*z+pan);y=int(800+(y-800)*z);r=int(r*q)
  pts=np.array([(x-r,y),(x-3,y-3),(x,y-r),(x+3,y-3),(x+r,y),(x+3,y+3),(x,y+r),(x-3,y+3)],np.int32)
  cv2.fillPoly(f,[pts],(255,244,190),cv2.LINE_AA)
 def angel(x,y,h,closed=0,phase=0):
  clock=float(t+starts[i]+phase)
  y+=13*sn(1.7*clock)
  if closed<1:
   im=B.creature_layer('angels/seraph',clock,h/1920,phase)
   stampimg(f,im,540+(x-540)*z,800+(y-800)*z,h*z,a=1-closed)
  if closed:
   p('fold',x,y,h,a=closed)
   for sign in (-1,1):
    p('pinion',x+h*.078+sign*h*.048,y+h*.008,h*.385,180+sign*14,a=closed,flip=sign==-1,anchor=.03)
 def sky(y):
  for j in range(3):p('cloud',87+436*j+29*sn((t+starts[i])*.53+j),y+105*(j%2),185,a=.94)
 def palace():
  p('seat',594,980,898)
  p('glory',594,826,607)
  for j,x in enumerate((293,790)):angel(x,340,442,phase=j*2)
  sky(1290)
 if i in (0,1,2):
  angel(540,791,842,smooth((starts[i]+t-3.52)/.67))
  sky(1350)
 elif i in (4,5,7):
  palace()
  fig('I',231,1452,762,shadow=False)
  if i==7:
   q=smooth((t-1.62)/.79)*(1-smooth((t-3.1)/.4))
   f=cv2.warpAffine(f,np.float32([[1,0,6*q*sn(t*39)],[0,1,9*q*sn(t*32)]]),(1080,1920),borderMode=cv2.BORDER_REFLECT)
   for j in range(6):
    k=smooth((t-3.02-.14*j)/1.28)
    p('smoke-pale',73+j*188,1550-k*(556+170*(j%2)),732,8*sn(t+j),k*.86)
 elif i==6:
  angel(540,909-90*smooth((t-2.39)/1.36),567,1)
  for sign in (-1,1):
   x,y=[(100,756),(114,1092),(259,933)][0 if t<1.26 else 1 if t<2.39 else 2]
   sparkle(540+sign*x,y-90*smooth((t-2.39)/1.36),49,1.3)
 elif i==8:
  angel(746,364,478)
  sky(1282)
  fig('I',298,2492,1860,shadow=False)
 elif i==9:
  p('altar',796,1260,378)
  fig('I',243,1459,922,shadow=False)
  q=smooth((t-.18)/3.52)
  angel(740-213*q,623-214*q,487)
  x=758-365*q;y=994-266*q
  p('ember',x,y,123,-26*q);sparkle(x,y,56)
 elif i in (10,11):
  if i==11:f=cv2.addWeighted(f,1-v,ground(11),v,0)
  fig('I',313,3800,3320,shadow=False)
  k=smooth(t/.84) if i==10 else 1
  x=918-327*k;y=514+398*k
  p('ember',x,y,141,-15*k,a=1 if i==10 else 1-smooth(t/.38))
  sparkle(x,y,88)
 elif i in (12,13):
  angel(540,829,563,smooth((t+.1)/.6) if i==13 else 0)
 elif i==14:
  p('mandorla',540,795,1304)
  p('caritas',540,772,495+19*sn(4*t))
  for j in range(2):angel(275+530*j,1228,384,phase=j)
  sparkle(540,732,40)
 elif i==15:
  for j,n in enumerate(B.NAMES9):
   x=299+j%3*241;y=660+j//3*239
   p(n,x,y,205 if j==0 else 181,a=1 if not j else 1-.58*smooth((t-1.27)/.66))
 elif i==16:
  p('hill-trees',505,1211,460)
  p('castle-blue',535,1170,505)
  p('cloud',256+20*t,829,172);p('cloud',816-12*t,851,169)
  angel(540,498,671)
 elif i in (17,18):
  z=1+.046*(starts[i]+t-starts[17])/(sum(nf)/24-starts[17])
  p('eden',540,807,1214)
  p('cherub',540,805+18*sn((starts[i]+t)*2),743)
  p('hill-cypresses',157,1328,338);p('hill-cypresses',945,1328,338,flip=True)
 j=max(k for k,(ss,_) in enumerate(pieces[i]) if ss==0 or now>=ss+.04)
 finish(f,i,t,titles[i],pieces[i][j][1])
 if i==18:f=cv2.convertScaleAbs(f,alpha=1-.96*smooth((now-nf[i]/24+.58)/.55))
 return f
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
 with Pool(4) as pool:pool.map(still if sys.argv[1]=='still' else render,list(map(int,sys.argv[2:])) or range(len(nf)),chunksize=1)
