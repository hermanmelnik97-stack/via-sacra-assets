"""Заглушка листа: рисует детали в клетках шаблона, как их нарисовал бы GPT.
Нужна только чтобы проверить нарезчик и движок до прихода настоящих листов."""
import sys; sys.path.insert(0, '..')
from PIL import Image, ImageDraw
from spec import *
INK=(62,40,28,255); BLUE=(70,95,160,255); BLUE2=(95,122,185,255); CREAM=(232,214,180,255); SKIN=(236,200,165,255)
def poly(d,pts,fill): d.polygon(pts,fill=fill,outline=INK,width=4)
def outfit():
    im=Image.new('RGBA',(W,HP),(0,0,0,0)); d=ImageDraw.Draw(im)
    for name,(x0,y0,x1,y1,pts) in CELLS.items():
        if name.startswith('robe'):
            X,wy=pts['waist']; w=.62*H; g=GROUND-14
            if name=='robe_stand': sh=[(X-w,wy),(X+w,wy),(X+w*1.25,g),(X-w*1.25,g)]; feet=[(X-w*.9,g),(X+w*.2,g)]
            elif name=='robe_walk_a': sh=[(X-w,wy),(X+w,wy),(X+w*1.7,g),(X-w*1.5,g)]; feet=[(X-w*1.3,g),(X+w*1.2,g)]
            elif name=='robe_walk_b': sh=[(X-w,wy),(X+w,wy),(X+w*1.45,g),(X-w*1.2,g)]; feet=[(X-w*.6,g),(X+w*.5,g)]
            elif name=='robe_kneel': sh=[(X-w,wy),(X+w,wy),(X+w*1.1,g-70),(X+w*2.0,g),(X-w*1.4,g)]; feet=[(X-w*1.9,g)]
            else: sh=[(X-w,wy),(X+w,wy),(x1-20,wy+18),(x1-22,wy+.95*H),(x1-45,g),(x1-110,g),(X+w*.7,wy+1.05*H),(X-w,wy+1.05*H)]; feet=[(x1-105,g)]
            for fx,fy in feet: d.ellipse([fx-6,fy-10,fx+58,fy+12],fill=SKIN,outline=INK,width=3)
            poly(d,sh,BLUE)
            for i in range(1,5):
                t=i/5; d.line([(X-w+2*w*t,wy+12),(X-w*1.2+2.4*w*t,min(g,wy+4*H)-20)],fill=(50,70,125,255),width=3)
            d.line([(X-w,wy+6),(X+w,wy+6)],fill=(150,100,50,255),width=10)
        elif name=='torso':
            cx,ny=pts['neck']; wy=pts['waist'][1]
            poly(d,[(cx-.85*H,ny+.2*H),(cx-.28*H,ny),(cx+.28*H,ny),(cx+.85*H,ny+.2*H),(cx+.66*H,wy),(cx-.66*H,wy)],BLUE)
            d.pieslice([cx-.3*H,ny-.22*H,cx+.3*H,ny+.22*H],0,180,fill=(0,0,0,0)); d.arc([cx-.3*H,ny-.22*H,cx+.3*H,ny+.22*H],0,180,fill=CREAM,width=9); d.arc([cx-.33*H,ny-.25*H,cx+.33*H,ny+.25*H],0,180,fill=INK,width=3)
            d.rectangle([cx-.3*H,ny-.3*H,cx+.3*H,ny-1],fill=(0,0,0,0))
            for i in (-1,1): d.line([(cx+i*.3*H,ny+.5*H),(cx+i*.45*H,wy-10)],fill=(50,70,125,255),width=3)
        else:
            (tx,ty),(bx,by)=pts['top'],pts['bottom']; r=.21*H
            d.rounded_rectangle([tx-r,ty-r,bx+r,by+r+(8 if name=='forearm' else 0)],radius=r,fill=BLUE2,outline=INK,width=4)
            if name=='forearm': d.rectangle([bx-r+3,by-2,bx+r-3,by+r+4],fill=CREAM,outline=INK,width=3)
            d.line([(tx-6,ty+10),(bx-4,by-14)],fill=(50,70,125,255),width=3)
    im.save('placeholder_outfit.png')
def hands():
    im=Image.new('RGBA',(W,HP),(0,0,0,0)); d=ImageDraw.Draw(im); cw,ch=HAND_CELL
    for i,n in enumerate(HANDS):
        x0,y0=(i%6)*cw,(i//6)*(ch+12); cx=x0+cw//2; wy=y0+HAND_WRIST_DY; w=40
        d.rounded_rectangle([cx-w,wy,cx+w,wy+110],radius=26,fill=SKIN,outline=INK,width=4)
        fingers={'pointing':[0],'blessing':[-1,0],'fist':[],'praying':[-1,0,1,2]}.get(n,[-1.5,-.5,.5,1.5])
        for f in fingers: d.rounded_rectangle([cx+f*18-8,wy+95,cx+f*18+8,wy+165 if n!='pointing' else wy+190],radius=8,fill=SKIN,outline=INK,width=3)
        d.ellipse([cx+w-14,wy+40,cx+w+16,wy+90],fill=SKIN,outline=INK,width=3)
    im.save('placeholder_hands.png')
outfit(); hands()
