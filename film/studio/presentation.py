from design import *
from frames import apply
import info as I
@cache(1)
def band():return tex.plate(W,H,940,247,1508)[0][1496:1799].copy()
@cache(60)
def letters(title,s):
 im=Image.new('RGBA',(1080,300));d=ImageDraw.Draw(im)
 lines=s.split('/')
 label(d,(540,72),title,63,I.INK,'uncial',860)
 for j,line in enumerate(lines):label(d,(540,181+63*(j-(len(lines)-1)/2)),line,56,(76,44,28),'fell-i',850)
 return paper.treat(np.array(im),28)
@cache(1)
def surround():return tex.border(W,H)
def finish(f,i,t,title,s,selected=None):
 mode,style=selected or edges[i][:2]
 if mode=='full':
  mix(f,band(),0,1496);mix(f,letters(title,s),0,1496)
 if style=='classic':mix(f,surround())
 else:apply(f,style)
 return f
edges=json.load(open('layouts.json'))
