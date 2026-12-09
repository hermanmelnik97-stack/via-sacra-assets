from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f=ImageFont.truetype(F,15); fb=ImageFont.truetype(F.replace('Sans.','Sans-Bold.'),17)
RED=(200,30,30); DR=(150,40,40); G=(205,205,215); EMPTY=(236,236,246)

def ghost(d,cx,NY,H):
    FY=NY+int(6.7*H); sh=NY+int(.25*H)
    d.polygon([(cx-int(.62*H),sh+int(.1*H)),(cx-int(.25*H),sh-int(.12*H)),(cx+int(.25*H),sh-int(.12*H)),(cx+int(.62*H),sh+int(.1*H)),
               (cx+int(.45*H),NY+int(2.7*H)),(cx+int(.62*H),FY-int(.35*H)),(cx-int(.62*H),FY-int(.35*H)),(cx-int(.45*H),NY+int(2.7*H))],fill=G)
    for s in(-1,1): d.line([(cx+s*int(.6*H),sh+int(.1*H)),(cx+s*int(.72*H),NY+int(2.6*H))],fill=G,width=int(.24*H))
    d.ellipse([cx-int(.5*H),FY-int(.14*H),cx-4,FY],fill=G); d.ellipse([cx+4,FY-int(.14*H),cx+int(.55*H),FY],fill=G)
    nw=int(.55*H); dp=int(.2*H)
    d.rectangle([cx-int(.35*H),NY-int(.25*H),cx+int(.35*H),NY],fill='white')
    d.pieslice([cx-nw//2,NY-dp,cx+nw//2,NY+dp],0,180,fill='white',outline=DR,width=2)
    d.ellipse([cx-5,NY-5,cx+5,NY+5],fill=RED)
    return FY, sh

def page(path, N=6, W=1536, Hp=1024, H=120, NY=90):
    im=Image.new('RGB',(W,Hp),'white'); d=ImageDraw.Draw(im); cw=W//N
    for i in range(N):
        x0=i*cw; cx=x0+cw//2
        d.rectangle([x0+3,3,x0+cw-3,Hp-3],outline=(170,170,190))
        d.rectangle([x0+4,4,x0+cw-4,NY-int(.3*H)],fill=EMPTY)
        FY,_=ghost(d,cx,NY,H)
        d.line([(x0+8,FY+2),(x0+cw-8,FY+2)],fill=RED,width=2)
        d.line([(cx,NY+8),(cx,FY-4)],fill=(235,195,195))
        d.text((x0+10,8),str(i+1),fill=(90,90,110),font=fb)
    im.save(path)

def single(path):
    S=Image.new('RGB',(1150,1330),'white'); d=ImageDraw.Draw(S)
    H=150; cx=300; NY=170
    d.rectangle([cx-170,40,cx+170,NY-45],fill=EMPTY)
    d.text((cx-160,52),'EMPTY: nothing drawn above',fill=(90,90,120),font=f)
    d.text((cx-160,72),'the collar. No neck, no stub.',fill=(90,90,120),font=f)
    FY,sh=ghost(d,cx,NY,H)
    d.line([(cx-200,FY+2),(cx+200,FY+2)],fill=RED,width=3)
    def L(y,a,b=None):
        d.line([(cx+150,y),(cx+250,y)],fill=DR); d.text((cx+260,y-9),a,fill=(30,30,30),font=f)
        if b: d.text((cx+260,y+11),b,fill=(30,30,30),font=f)
    L(NY-25,'NECKLINE POINT (red dot): centre of the empty neck opening,','on the cell centre line, at the same height in every cell.')
    L(NY+30,'Opening: U-shaped, 0.55 head wide, 0.2 head deep.','The collar edge is a clean dark outline. The inside is empty.')
    L(sh+40,'Shoulder line: 0.25 head below the neckline point.')
    L(NY+int(2.7*H),'Waist: about 2.7 heads below the neckline point.')
    L(FY+2,'Soles on the red ground line: 6.7 heads below the neckline point.','Seated, kneeling, bowing: same neckline height, body is shorter.')
    d.text((40,FY+80),'Arms and hands are part of the body. The head is added later UNDER the body,',fill=(0,0,0),font=fb)
    d.text((40,FY+104),'so the collar edge must hide the bottom of any neck placed behind it.',fill=(0,0,0),font=fb)
    S.save(path)

if __name__=='__main__':
    page('body_page_template.png'); single('body_template.png')
