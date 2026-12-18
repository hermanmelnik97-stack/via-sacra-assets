from pages import layout
from design import *
from multiprocessing import Pool
titles=['The forbidden fruit','The Book of Genesis','The Fall','Good and evil','A mystery','In the garden','Two possibilities','The Sistine Chapel','Why an apple?','A curious pattern','The twelfth century','One hypothesis','Medieval art','Cain’s wife','Coming next','Coming next']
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
 from illuminations import compose
 scene=compose(i,t,stampimg)
 if scene is not None:return scene
 now=t; u=t/(nf[i]/24);v=smooth(u);sn=math.sin;pi=math.pi
 t=now/ratio[i]
 b=['land','leaf','leaf','lap','vellum','land','vellum','land','lap','lap','lap','lap','land','night','vellum','vellum'][i]
 if i in (9,11):b='vellum'
 f=np.empty((H,W,3),np.uint8);f[:1420]=bg(b)
 z=1+(.063*v if i%2==0 else .063*(1-v));pan=0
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
 def flowers():
  for x,n,h in [(74,'rose-bush',234),(994,'lily',257),(198,'flowers-white',102),(898,'flowers-blue',119)]:
   p(n,x,1370,h,rot=2.4*sn(t+x),anchor=1)
 def garden(fruit='pome',people=True):
  p('cloud',208+18*t,350,112,g=.4);p('cloud',878-14*t,229,118,g=.4)
  p('eden',540,695,1108,1.1*sn(t))
  for j,(x,y) in enumerate([(233,476),(350,308),(544,250),(703,425),(833,312),(455,495),(584,577)]):
   n=fruit if isinstance(fruit,str) else fruit[j%len(fruit)]
   p(n,x+7*sn(t+j),y+3*sn(t*1.52+j),95,7*sn(t+j))
  if people:
   fig('M',211,1299,678,False,-33+39*smooth((t-.3)/2.69))
   fig('E',876,1303,695,True,-19+21*sn(t*1.32))
   p('snake-green',512,1028,260,5*sn(t*2))
  flowers()
 def emblem(n,x,y,h,angle=0,alpha=1):
  p(n,x,y,h,angle,alpha)
  if alpha>.9:sparkle(x-h*.23,y-h*.18,h*.088,1)
 def labelbook():
  p('codex',540,717,663)
  tx('Genesis',310,534,70,red,'uncial',336)
  tx('2:17',310,671,63,ink,'fell')
  tx('3:6',310,813,63,ink,'fell')
 def roundel(n,x,y,r,alpha=1):
  p('round',x,y,r,0,alpha);emblem(n,x,y,r*.64,6*sn(t*1.2+x),alpha)
 if i==0:
  garden()
  if t>=4.55:
   k=smooth((t-4.55)/.67);roundel('pome',540,652,203+424*k,k)
 elif i in (1,2):
  labelbook()
  tx('The Fall',749,527,63,red,'uncial',332)
  if i==1:
   tx('apple?',748,741,83,ink,'fell-i',313,smooth((t-1.6)/.64))
   p('quill',935-264*v,1110-153*v,307,11*sn(t*3))
  else:
   tx('apple?',748,741,83,ink,'fell-i',313,1-smooth(t/.89))
   tx('fruit',748,741,98,red,'fell-i',313,smooth((t-.69)/.55))
  p('inkwell',238,1144,208);p('vine-scroll',536,237,203,85)
 elif i==3:
  p('eden',540,690,1202)
  p('round',540,712,668)
  for j,(s,y) in enumerate([('The tree',532),('of the knowledge',658),('of good',772),('and evil',872)]):
   tx(s,540,y,81,red if j==0 else ink,'uncial' if j==0 else 'fell-i',522,smooth((t-[0,1.68,3.35,4.0][j])/.42))
 elif i==4:
  p('round',540,603,716);tx('?',540,582,440,red);tx('Genesis 3:6',540,1091,76,ink)
 elif i==5:
  garden(['fig','bunch','pome'],False)
  p('rabbit-white',268+28*t,1172+11*sn(t*6),182)
  p('dove',92+t*180,175+42*sn(t*2.7),118,9*sn(t*2))
 elif i==6:
  for j,(n,s) in enumerate([('fig','Fig'),('bunch','Grapes')]):
   k=.34+.66*smooth((t-[0,1.57][j])/.41);x=282+519*j
   roundel(n,x,622,451,k);tx(s,x,983,95,red,'uncial',403,k)
  p('vine-scroll',535,225,222,90)
 elif i==7:
  p('arch-round-cream',530,729,1203)
  p('eden',540,867,779)
  for j in range(5):p('figleaf',293+j*123,704-158*sn(j*pi/4),177,16*(j-2))
  if t<3.41:
   p('quill',686+60*sn(4*t),651+75*sn(2*t),450,18*sn(2*t))
  else:roundel('figleaf',540,796,614,smooth((t-3.41)/.52))
  flowers()
 elif i==8:
  roundel('pome',540,649,721)
  tx('?',536,1080,183,iv)
 elif i==9:
  tx('Temptation',540,209,94,red);tx('Transformed',540,330,92,blue)
  for j,n in enumerate(['fig','bunch','pome']):
   k=.60+.40*smooth((t-.25-j*.74)/.53)
   x=210+320*j
   p('folio',x,771+34*(1-k),534,0,k)
   p('eden',x,767+34*(1-k),330,0,k)
   p(n,x,691+34*(1-k),123,0,k)
  tx('Azzan Yadin-Israel',540,1180,79,ink,'fell-i')
  if t>4.6:sparkle(868,663,56)
 elif i==10:
  tx('France',540,177,118,iv)
  tx('12th century',540,353,86,(247,199,96),'fell',498,smooth((t-1.33)/.6))
  p('hill-trees',509,1189,418)
  p('castle-blue',540,878,599)
  for j,(x,y) in enumerate([(540,624),(220,848),(855,814),(325,1134),(767,1119)]):
   q=smooth((t-[.16,3.92,4.44,4.92,5.46][j])/.42);roundel('pome',x,y,(327 if j==0 else 204)*q,q)
 elif i==11:
  tx('Old French',540,208,87,red)
  tx('pom',540,409,210,blue,'fell-i')
  k=smooth((t-4.6)/1.35)
  for j,n in enumerate(['fig','bunch','pome']):
   x=540+(j-1)*300*(1-k)
   p(n,x,730,236+k*196,7*sn(t+j),1-k if j!=2 else 1)
  tx('fruit',540-245*k,1097,122,red,'fell-i',379)
  tx('to',540,1097,74,ink,'fell-i',130,k)
  tx('apple',789,1097,122,red,'fell-i',379,k)
  if k>.86:sparkle(466,695,44)
 elif i==12:
  garden()
 elif i==13:
  p('hill-cypresses',487,987,399)
  p('moon',677,255,190)
  fig('L',210+49*t,1280,779,bob=8*abs(sn(t*4)))
  p('round',771,692,342);tx('?',765,675,222,red)
  flowers()
 elif i in (14,15):
  tx('MYSTERIA',540,201,88,red)
  roundel('pome',540,597,528)
  tx('100 Mysteries',540,989,97,blue)
  tx('of Christianity',540,1123,85,red,'fell-i')
 j=max(k for k,(ss,_) in enumerate(pieces[i]) if ss==0 or now>=ss+.04)
 f[1420:]=np.vstack((bg(b)[1170:1420][::-1],bg(b)[1170:1420]))
 f=layout(f,i,titles[i],pieces[i][j][1],u)
 lib.glint(f.ctypes.data,W,1371,((t+i*1.7)%4.8)/4.8*1920-654)
 if i==15:f=cv2.convertScaleAbs(f,alpha=1-.96*smooth((now-nf[i]/24+.58)/.55))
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
