from design import *
im=Image.open('art/wall.png')
w,h=im.size
m=Image.new('L',im.size);d=ImageDraw.Draw(m)
def xy(l):return [(round(x/.6),round(y/.6)) for x,y in l]
d.polygon(xy([(153,412),(151,245),(155,218),(166,197),(184,176),(196,166),(209,176),(231,204),(240,226),(242,411)]),fill=255)
ar=np.array(im);x,y=np.meshgrid(np.arange(w)*.6,np.arange(h)*.6)
gl=np.exp(-((x-217)**2+(y-314)**2)/7850)
base=Image.fromarray(np.uint8(np.stack([98+152*gl,49+142*gl,23+58*gl],2)))
d=ImageDraw.Draw(base)
for j in range(6):
 y0=205+j*42
 d.line(xy([(145,y0),(248,y0)]),fill=(132,67,30),width=2)
 d.line(xy([(181+j%2*34,y0),(181+j%2*34,y0+42)]),fill=(132,67,30),width=2)
d.rectangle((247,639,412,707),fill=(86,41,20));d.rectangle((245,634,413,642),fill=(216,143,54))
fl=prop('candle');fl.thumbnail((72,190));base.paste(fl,(329,641-fl.height),fl)
base=Image.fromarray(np.uint8(tex.pigment(np.asarray(base),107,.18)))
im.paste(base,mask=m);d=ImageDraw.Draw(im)
d.line(xy([(153,412),(151,245),(155,218),(166,197),(184,176),(196,166),(209,176),(231,204),(240,226),(242,411),(153,412)]),fill=ink,width=11,joint='curve')
im.save('art/open.png')
