import json, sys
from PIL import Image, ImageDraw, ImageFont
import os
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
idx=json.load(open(f'{R}/workshop/props.json'))
cats=[]; [cats.append(v['cat']) for v in idx.values() if v['cat'] not in cats]
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
os.makedirs(f'{R}/examples/props',exist_ok=True)
for cat in cats:
    items=[v for v in idx.values() if v['cat']==cat]
    cols=11; cw,chh=130,140
    rows=(len(items)+cols-1)//cols
    S=Image.new('RGB',(cols*cw,rows*chh),(200,200,200))
    d=ImageDraw.Draw(S)
    for i,v in enumerate(items):
        x,y=(i%cols)*cw,(i//cols)*chh
        d.rectangle([x+2,y+2,x+cw-3,y+chh-3],fill=(255,255,255) if (i//cols+i)%2 else (235,240,250))
        im=Image.open(f"{R}/kit/props/{cat}/{v['name']}.png"); im.thumbnail((cw-10,chh-28))
        S.paste(im,(x+(cw-im.width)//2,y+5+(chh-28-im.height)//2),im)
        d.text((x+4,y+chh-20),v['name'][:20],fill=(0,0,0),font=f)
    S.save(f'{R}/examples/props/{cat}.png')
