import os, sys, json
from PIL import Image,ImageDraw
sys.path[:0]=['src/tools','src/film']
from assemble import Kit
k=Kit()
roles={"I":("m-old-06","s1-02",0,1)}
os.makedirs('cast',exist_ok=True)
sheet=Image.new('RGB',(1260,1200),'#b6b790')
for i,(id,(h,b,halo,gesture)) in enumerate(roles.items()):
 arms=dict(F=k.make_arm('F','arm2-long-down-a',b),B=k.make_arm('B','arm2-'+['wide-down-b','long-open-a','wide-fist-b'][gesture],b))
 im,info=k.render(h,b,halo=halo,arms=arms,scale=3.5,seed=5,info=True,hold={'B':'liturgy-passion/crozier'} if id=='B' else None)
 im.save('cast/'+id+'.png');json.dump(info,open('cast/'+id+'.json','w'))
 im.thumbnail((244,375));x=i%5*252;y=i//5*400;sheet.paste(im,(x+(252-im.width)//2,y),im);ImageDraw.Draw(sheet).text((x+120,y+375),id,fill='black')
sheet.save('cast.jpg',quality=92)
