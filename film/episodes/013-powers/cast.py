import os, sys, json
from PIL import Image,ImageDraw
sys.path[:0]=['src/tools','src/film']
from assemble import Kit
k=Kit()
# id: head, body, halo, right arm, left arm, held props
roles={'P':('m-old-02','s1-00',1,'long-down-a','long-open-a',{'B':'liturgy-passion/gospel-book'}),'Q':('m-mix-11','s10-03',1,'long-down-a','long-open-a',{'B':'liturgy-passion/gospel-book'})}
os.makedirs('cast',exist_ok=True)
sheet=Image.new('RGB',(1260,420),'#b6b790')
for i,(id,(h,b,halo,ra,la,hold)) in enumerate(roles.items()):
 arms=dict(F=k.make_arm('F','arm2-'+ra,b),B=k.make_arm('B','arm2-'+la,b))
 im,info=k.render(h,b,halo=halo,arms=arms,scale=3.5,seed=5,info=True,hold=hold)
 im.save('cast/'+id+'.png');json.dump(info,open('cast/'+id+'.json','w'))
 im.thumbnail((244,375));x=i*252;sheet.paste(im,(x+(252-im.width)//2,0),im);ImageDraw.Draw(sheet).text((x+120,385),id,fill='black')
sheet.save('cast.jpg',quality=92)
