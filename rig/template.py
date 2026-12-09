from PIL import Image, ImageDraw, ImageFont
from spec import *
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f=ImageFont.truetype(F,15); fb=ImageFont.truetype(F.replace('Sans.','Sans-Bold.'),18)
RED=(200,30,30); BLUE=(40,90,200); G=(214,214,224); L=(175,175,195)
def dot(d,x,y,r=7): d.ellipse([x-r,y-r,x+r,y+r],fill=RED)
def outfit():
    im=Image.new('RGB',(W,HP),'white'); d=ImageDraw.Draw(im)
    for name,(x0,y0,x1,y1,pts) in CELLS.items():
        d.rectangle([x0+2,y0,x1-2,y1],outline=L)
        d.text((x0+8,y0+4),name.upper().replace('_',' '),fill=(70,70,100),font=fb)
        cx=(x0+x1)//2
        if name.startswith('robe'):
            wy=pts['waist'][1]
            d.line([(cx-90,wy),(cx+90,wy)],fill=BLUE,width=3)
            d.line([(x0+10,GROUND),(x1-10,GROUND)],fill=RED,width=3)
            w=.62*H
            if name=='robe_stand': d.polygon([(cx-w,wy),(cx+w,wy),(cx+w*1.25,GROUND-12),(cx-w*1.25,GROUND-12)],fill=G)
            elif 'walk' in name: d.polygon([(cx-w,wy),(cx+w,wy),(cx+w*1.6,GROUND-12),(cx-w*1.6,GROUND-12)],fill=G)
            elif name=='robe_kneel': d.polygon([(cx-w,wy),(cx+w,wy),(cx+w*.9,GROUND-60),(cx+w*1.9,GROUND-8),(cx-w*1.4,GROUND-8)],fill=G)
            else:
                X=pts['waist'][0]; d.polygon([(X-w,wy),(X+w,wy),(x1-18,wy+18),(x1-18,wy+.95*H),(x1-40,GROUND-12),(x1-110,GROUND-12),(X+w*.7,wy+1.05*H),(X-w,wy+1.05*H)],fill=G)
            dot(d,*pts['waist'])
            if name=='robe_seat': d.line([(pts['waist'][0]-90,wy),(pts['waist'][0]+90,wy)],fill=BLUE,width=3)
        elif name=='torso':
            ny,wy=pts['neck'][1],pts['waist'][1]
            d.polygon([(cx-.85*H,ny+.18*H),(cx-.25*H,ny),(cx+.25*H,ny),(cx+.85*H,ny+.18*H),(cx+.62*H,wy),(cx-.62*H,wy)],fill=G)
            d.pieslice([cx-.28*H,ny-.2*H,cx+.28*H,ny+.2*H],0,180,fill='white',outline=RED,width=2)
            d.line([(cx-90,wy),(cx+90,wy)],fill=BLUE,width=3); dot(d,cx,ny,6); dot(d,cx,wy,6)
        else:
            (tx,ty),(bx,by)=pts['top'],pts['bottom']; r=.2*H
            d.rounded_rectangle([tx-r,ty-r,bx+r,by+r],radius=r,fill=G)
            d.ellipse([tx-r,ty-r,tx+r,ty+r],outline=RED,width=2); d.ellipse([bx-r,by-r,bx+r,by+r],outline=RED,width=2)
            dot(d,tx,ty,5); dot(d,bx,by,5)
    x=1040; y=650
    for t in ['Red dots = joints. Blue line = waist.',
              'Each piece stays inside its cell and keeps',
              'its joints exactly on the red dots.',
              'Arms hang straight down, joint ends round.',
              'Torso: no arms, no neck; empty U neckline.',
              'Robe pieces: from the waist to the feet,',
              'feet on the red ground line.',
              'Do not draw dots, lines or grey shapes.']:
        d.text((x,y),t,fill=(40,40,40),font=f); y+=24
    im.save('outfit_template.png')
def hands():
    im=Image.new('RGB',(W,HP),'white'); d=ImageDraw.Draw(im); cw,ch=HAND_CELL
    for i,n in enumerate(HANDS):
        x0,y0=(i%6)*cw,(i//6)*(ch+12)
        d.rectangle([x0+2,y0+2,x0+cw-2,y0+ch],outline=L)
        d.text((x0+8,y0+6),f'{i+1} {n.upper().replace("_"," ")}',fill=(70,70,100),font=fb)
        cx=x0+cw//2; wy=y0+HAND_WRIST_DY
        d.rounded_rectangle([cx-.22*H*2,wy-8,cx+.22*H*2,wy+.85*H*2],radius=40,fill=G)
        d.line([(cx-70,wy),(cx+70,wy)],fill=RED,width=3); dot(d,cx,wy,7)
    d.text((12,HP-22),'One hand per cell, hanging DOWN from the wrist. The wrist is a flat cut on the red line, centred on the dot. Skin only, no sleeve or cuff.',fill=(40,40,40),font=f)
    im.save('hands_template.png')
outfit(); hands()
