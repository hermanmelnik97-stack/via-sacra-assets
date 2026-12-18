from design import *
import bestiary as B
from presentation import finish
import info as I

def rubric(P,s,y,sz=56,face='fell-i',c=I.RED,start=-1):
 P.layer(I.text(s,(540,y),I.F(face,sz),c),start,.56)
@cache(4)
def page(k):
 I.R=np.random.default_rng(42+k)
 p=B.Page(21+k);P=p.P
 if k==3:
  I.title_block(P,'the nine choirs','Episode one',-1)
  B.miniature(P,110,620,970,1660,'pink',-1.6,'ground')
  B.miniature(P,110,620,970,1660,'pink',-1.6,'frame',p.over)
  rubric(P,'The first of the nine',475,54,'fell',I.INK)
  rubric(P,'traditional angelic orders:',541,54,'fell',I.INK)
  rubric(P,'the Seraphim.',1752,72,'uncial',I.RED,2.52)
 if k==6:
  I.title_block(P,'Isaiah 6:2','Six wings',-1)
  B.miniature(P,122,468,958,1266,'gold',-1.5)
  B.body(P,['wo cover their faces,','two cover their feet,','and two are used to fly.'],185,1370,-.4,letter='T',size=65,lead=96,red=(2,))
  for layer,t0 in zip(P.layers[-3:],[0,1.05,2.25]):layer.update(t0=t0,dur=.5)
 if k==12:
  I.title_block(P,'the meaning of the name','Seraphim',-1)
  B.miniature(P,139,461,941,1192,'pink',-1.5)
  B.body(P,['heir name is traditionally','connected with burning.','Their covered faces suggest','reverence before God.'],176,1302,-.4,letter='T',size=55,lead=95,red=(1,3))
  for layer,t0 in zip(P.layers[-4:],[0,1.05,nf[12]/24,nf[12]/24+1.23]):layer.update(t0=t0,dur=.6)
 if k==15:
  I.title_block(P,'the hierarchy','Nine orders',-1)
  B.miniature(P,114,470,966,1322,'gold',-1.5)
  B.body(P,['n the traditional','hierarchy they stand','closest to God.'],193,1423,-.4,letter='I',size=65,lead=90,red=(2,))
 return p
def draw_page(i,t):
 k=12 if i==13 else i
 tt=t+nf[12]/24 if i==13 else t
 p=page(k)
 f=p.frame(tt)
 if k==3:
  f=B.reel_frame(f,t*1.65+.25,dict(today=0));f=p.frame(tt,f,p.over.layers)
 return np.clip(f,0,255).astype('uint8')
