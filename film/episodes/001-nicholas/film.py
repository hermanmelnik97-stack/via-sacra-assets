from pages import layout
from design import *
from multiprocessing import Pool
titles=['Why at night?','Three sisters','Nicholas','His inheritance','Bishop of Myra','An old legend','The dowry','Three daughters','The father’s despair','The first gift','The eldest','The second gift','The third gift','A secret','Three golden balls','A new life','Santa Claus','One hundred saints','A shared name','Saint Nicholas']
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
 u=t/(nf[i]/24);v=smooth(u);sn=math.sin;pi=math.pi
 now=t;t/=ratio[i]
 b=['night','land','land','room','leaf','land','vellum','room','dusky','night','land','room','night','night','lap','leaf','night','vellum','lap','lap'][i]
 if i==3 and t>=6.26:b='land'
 if i==5 and t>4.76:b='room'
 if i==9 and t<1.88:b='land'
 if i==15 and t>3.32:b='land'
 f=np.empty((H,W,3),np.uint8);f[:1420]=bg(b)
 z=1+(.066*v if i%2==0 else .066*(1-v));pan=0
 if i==9 and t<3.55:f[:1420]=cv2.addWeighted(bg('land'),1-smooth((t-1.6)/1.7),bg('night'),smooth((t-1.6)/1.7),0)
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
 def town(moon=False):
  if moon:p('moon',564 if i==16 and t>3.25 else 490 if i in (0,16) else 417,243,142,8,g=.25)
  p('cloud',835-t*12,357,116,a=.72,g=.3);p('cloud',104+t*21,447,90,a=.65,g=.3)
  p('hill-cypresses',293,1000,329,anchor=1,g=.45);p('hill-fields',811,1017,302,anchor=1,g=.45)
  for n,x,h in [('house-roman',133,229),('house-cluster',373,316),('church-bell-tower',655,428),('house-simple',899,250)]:p(n,x,1030,h,anchor=1,g=.66)
  for x in (64,1014):p('cypress',x,1178,680,anchor=1,flip=x>550,g=.8)
 def flowers():
  for x,n,h in [(86,'rose-bush',239),(998,'lily',231),(198,'flowers-white',110),(877,'flowers-blue',119)]:
   p(n,x,1370,h,rot=2.4*sn(t+x),anchor=1)
 def sisters(h=736,base=1283):
  fig('A',235,base,h,bob=4*sn(t*1.6));fig('E',853,base-10,h*.93,True,-15+13*sn(t*1.4),bob=4*sn(t*1.4+3));fig('D',529,base+12,h*.98,True,bob=3*sn(t*1.6+1))
 def house(x=900):
  p('open',x,835,1060);p('roof',x,235,191)
 def three(y=425):
  for j in range(3):
   q=smooth((t-2.94-j*.32)/.4);x=540+(j-1)*230
   p('ball',x,y+abs(1-j)*73+70*(1-q),4+q*163,rot=(q-1)*50,a=q)
   if q>.85:sparkle(x-22,y+abs(1-j)*73-33,49,j*3)
 def window():
  p('window-double',540,542,533)
 def winter():
  for k in range(87):
   x=int((k*127.17+sn(k+t)*31+t*7)%1078);y=int((k*59.16+t*(55+k%31))%1370);cv2.circle(f,(x,y),k%4+1,iv,-1,cv2.LINE_AA)
 if i==0:
  town(True);house(914)
  hx,hy=fig('N',267,1349,979,False,-14+22*smooth((t-.53)/1.64)-5*sn(1.33*t))
  p('purse-red',hx-10,hy-48,133,4*sn(2*t))
  for j in range(2):p('money-bag',689+166*j,1268-j*20,182,-4+8*j)
  sparkle(hx+22,hy-91,36);sparkle(720,1280,48,3);sparkle(874,1260,30,1)
  if t>2.95:sparkle(900,722,61,2)
 elif i==1:
  town();sisters(790);flowers()
  p('ring-jewel',540,332+12*sn(t*1.9),209,rot=8*sn(1.5*t),a=smooth((t-1.3)/.45))
  if t>1.8:sparkle(540,249,50)
 elif i==2:
  p('cloud',280+20*t,362,113);p('sun-face',677,326,221,5*sn(t));p('villa-cypresses',535,1037,575,anchor=1)
  fig('H',234,1271,771);fig('W',824,1271,747,True);p('cradle',540,1160+4*sn(4*t),279,rot=4*sn(4*t));flowers()
 elif i==3:
  if t<4.27:
   window()
   a=1-smooth((t-1.47)/1.98)
   fig('H',219,1260,819,a=a,shadow=False);fig('W',866,1260,819,True,a=a,shadow=False)
   fig('L',535,1300,665+v*80);p('candle',151,1218,230);p('candle',929,1218,230)
  elif t<6.26:
   p('casket-open',541,840,745);p('coins',520,823,322);p('coins',229,1148,215);p('purse-red',826,1154,230)
   for j in range(6):sparkle(292+j*93,722+93*sn(j*3),44,j)
  else:
   town();hx,hy=fig('Y',236,1293,902,False,-18+25*smooth((t-6.3)/1.4));rx,ry=fig('R',837,1284,773,True,-32+20*smooth(t-7))
   r=smooth((t-7.3)/1.6);p('purse-red',(hx-17)*(1-r)+(rx+12)*r,(hy-43)*(1-r)+(ry-52)*r,119,15*r);flowers()
 elif i==4:
  p('mandorla',540,750,1236,0);fig('B',483,1325,1048,shadow=False);p('lily',187,1174,310);p('lily',893,1174,310,flip=True)
 elif i==5:
  if t<4.76:
   town();p('house-porch',544,1332,750,anchor=1);p('dove',134+t*150,332+30*sn(t*3),131,rot=5*sn(t*3));flowers()
  else:
   window();fig('P',328,1301,964);p('table',758,1099,379);p('bowl',749,886,108);p('jug',903,1194,170)
 elif i==6:
  p('chest-blue',529,1032,474);p('ring-jewel',539,441,260,5*sn(t));p('coins',298,1185,214,a=smooth((t-.56)/.52));p('money-bag',794,1139,292,a=smooth((t-.86)/.52));sparkle(534,342,58);sparkle(274,1152,48,2)
  tx('A dowry',540,644,93,red,'uncial',650,smooth((t-1.72)/.39))
 elif i==7:

  for j,n in enumerate('ADE'):p('med'+n,283+j*257,431-101*(j==1),252,0,a=smooth((t-j*.38)/.3))
  fig('Q',323,1332,796,False,-32+22*sn(t*1.1));p('table',793,1144,364);p('bowl',755,938,96)
 elif i==8:
  p('window-barred',691,526,560)
  fig('P',332,1910,1536)
  p('table',849,1282,382);p('oil-lamp',750,961,261,1*sn(6*t));sparkle(825,896,34,2)
 elif i==9:
  if t<3.6:
   town();p('moon',630,360+(1-smooth((t-1.8)/1.6))*440,153,a=smooth((t-1.65)/1.5))
   fig('G',232+132*t,1296,906,bob=13*abs(sn(t*5.2)));flowers()
  else:
   town(True);house(884)
   r=smooth((t-4.4)/.53);back=smooth((t-5.01)/.56);ang=-30+49*r-23*back
   hx,hy=fig('Y',233,1334,875,False,ang)
   k=max(0,min(1,(t-4.91)/1.16))
   if k>0:hx,hy=504,674
   x=hx+(882-hx)*k;y=hy-49+(778-hy+49)*k-250*4*k*(1-k)
   p('purse-red',x,y,128-58*k,-68*k,1-smooth((k-.84)/.16))
   if k<1:sparkle(x+36,y-14,32)
   else:sparkle(918,794,77,2)
 elif i==10:
  p('arch-round-cream',539,1298,1097,anchor=1);p('ring-jewel',542,477,165,5*sn(t));sparkle(542,418,33)
  fig('M',773,1289,733,True,-27+24*v);fig('A',311,1290,732);flowers()
 elif i==11:
  window();fig('D',327,1291,919);p('table',783,1116,397);p('money-bag',755,813-5*sn(v*pi),265,rot=5*(1-v));sparkle(791,786,40)
 elif i==12:
  town(True)
  if t<2.02:
   house(912);fig('E',765,1305,623,True,-12+10*sn(t*2));fig('G',127+t*100,1320,879,bob=10*abs(sn(5*t)));p('purse-red',241+t*100,973,135,rot=9*sn(5*t))
  else:
   p('house-simple',789,1093,620,anchor=1)
   q=smooth((t-1.92)/1.8);hx,hy=fig('Y',266,1306,910,False,-14+8*sn(t*1.72))
   p('purse-red',hx-18,hy-53,128)
   fig('Q',1112-291*q,1302,836,True,-29+34*q,bob=11*abs(sn(5*t))*(1-q));p('lantern',1179-291*q,1040,174,rot=8*sn(t*4)*(1-q))
 elif i==13:
  town(True);fig('Y',225,1850,1480,False,-37+32*smooth(t/1.35));fig('P',888,1794,1372,True)
 elif i==14:
  p('mandorla',540,777,1160);fig('N',456,1363,853,False,-28+40*smooth(t/3),shadow=False);three(296)
 elif i==15:
  if t<3.32:
   for j,(n,x,y) in enumerate([('A',540,480),('D',319,949),('E',762,949)]):
    q=smooth((t-.25-.55*j)/.55);p('ball',x,y,386,0,1-q);p('med'+n,x,y,340+q*72,0,q)
  else:
   town();sisters(815);flowers();p('dove',190+188*(t-3.32),384-52*(t-3.32),129,rot=10*sn(t*3))
 elif i==16:
  town(True)
  if t<3.25:
   house(914);hx,hy=fig('N',266,1351,981,False,-18+25*v);p('purse-red',hx-6,hy-46,119)
  else:
   p('fir-ornate',823,1325,1000,anchor=1);p('star',819,330,160);sparkle(823,315,53)
   x=321+28*(t-3.25);p('purse-red',x-94,994,382,-18)
   hx,hy=fig('F',x,1310,869,False,-8+17*sn(3*t));p('cap',x-24,426,161,rot=5)
   p('letter-sealed',hx-35,hy-45,115,rot=12);winter()
 elif i==17:
  tx('Via Sacra',540,325,94,red);p('medN',540,727,552)
  tx('100 Saints',540,1111,107,blue,a=smooth((t-.97)/.44));tx('I   ·   Saint Nicholas',540,1249,61,red,'fell-i',a=smooth((t-2.03)/.5))
 elif i==18:
  p('letter-sealed',540,1172,249,rot=4*sn(t*1.5));p('quill',805,1072,386,-16+4*sn(t*2))
  for j,(s,d) in enumerate(zip(['Nick','Nicholas','Nicole','Nicolas','Nico'],[.46,1.08,1.76,2.38,2.98])):
   q=smooth((t-d)/.32);tx(s,540,303+j*143+17*(1-q),109,iv if j%2==0 else (255,201,85),'fell-i',760,q)
 elif i==19:
  p('medN',540,636,671);tx('Saint Nicholas',540,1123,87,iv,'uncial',822)
  for j in range(3):p('ball',416+j*124,942-26*(j==1),123);sparkle(412+j*124,910,33,j)
 j=max(k for k,(ss,_) in enumerate(pieces[i]) if ss==0 or now>=ss+.04)
 f[1420:]=np.vstack((bg(b)[1170:1420][::-1],bg(b)[1170:1420]))
 f=layout(f,i,titles[i],pieces[i][j][1],u)
 lib.glint(f.ctypes.data,W,1371,((t+i*1.7)%4.8)/4.8*1920-654)
 if i==19 and u>.82:f=cv2.convertScaleAbs(f,alpha=1-.96*smooth((u-.82)/.18))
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
