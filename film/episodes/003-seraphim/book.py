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
 return p
def draw_page(i,t):
 k=12 if i==13 else i
 tt=t+nf[12]/24 if i==13 else t
 p=page(k)
 f=p.frame(tt)
 return np.clip(f,0,255).astype('uint8')
