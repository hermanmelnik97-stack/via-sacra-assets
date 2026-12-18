from PIL import Image,ImageDraw
import film,frames,pages
from timing import nf
import numpy as np
from design import tex
import illuminations
# Preview the base catalogue without episode-specific overrides.
illuminations.ROWS = [["full", "classic"] for _ in nf]
items=[('gate','native',0),('initial','ivy',1),('rubric','mosaic',7),('relic','braid',10),('seal','plumes',15),('portico','laurel',5),('roundel','roses',8),('diptych','pearls',6),('triptych','mosaic',5),('notes','roses',5),('lunette','laurel',1),('registers','braid',11),('plates','scroll',9),('whole','roses',12),('seal_top','diamonds',13),('choir','vine',11),('icon','diamonds',3)]
canvas=Image.new('RGB',(1800,1890),'#f8efd9');d=ImageDraw.Draw(canvas)
d.text((36,22),'Via Sacra',font=tex.font('uncial',60),fill='#842a1c')
d.text((1760,62),'17 compositions   /   10 borders',font=tex.font('fell-i',43),fill='#50382e',anchor='rm')
for j,(name,style,index) in enumerate(items):
 x=33+j%6*292;y=117+j//6*583
 film.layout=lambda f,i,title,s,u:pages.layout(f,i,title,s,u,[name,style])
 im=Image.fromarray(film.paint(index,nf[index]/24*(.40 if index in [5,11,0] else .80)))
 canvas.paste(im.resize((279,496),Image.Resampling.LANCZOS),(x,y))
 d.text((x+140,y+523),name,font=tex.font('fell',29),fill='#332619',anchor='mm')
 d.text((x+140,y+555),style,font=tex.font('fell-i',24),fill='#8b311d',anchor='mm')
x=1493
for j,name in enumerate(frames.styles):
 y=1285+j*55
 canvas.paste(Image.fromarray(frames.strip(name,274)).transpose(Image.Transpose.ROTATE_90).resize((274,23)),(x,y))
 d.text((x+137,y+35),name,font=tex.font('fell-i',22),fill='#532a1d',anchor='mm')
canvas.save('ViaSacra_Layouts.jpg',quality=95,subsampling=0)
canvas.resize((1080,1134)).save('preview.jpg',quality=92)
