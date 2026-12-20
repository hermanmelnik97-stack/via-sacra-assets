import os, sys, json
from PIL import Image,ImageDraw
sys.path[:0]=['src/tools','src/film']
from assemble import Kit
k=Kit()
roles={'N':('m-old-06','s10-00',1,1),'B':('m-old-06','s10-00',1,2),'Y':('m-young-07','s1-00',1,1),'G':('m-young-07','s1-00',1,0),'P':('m-old-08','s15-04',0,0),'Q':('m-old-08','s15-04',0,1),'A':('w-expr-20','s2-02',0,0),'D':('w-02','s2-00',0,0),'E':('w-13','s4-01',0,1),'M':('m-young-03','s1-02',0,1),'H':('m-mix-19','s17-02',0,0),'W':('w-04','s2-03',0,0),'R':('m-mix-18','s17-00',0,1),'L':('m-young-06','s1-00',0,0),'F':('m-old-06','s1-00',0,1)}
extra={'V':('m-young-07','s1-00','long-down-a','long-open-a',{'B':'weapons-tools/shepherd-crook'}),
 'C':('m-young-06','s17-00','long-down-a','long-open-a',None),
 'S':('child-03','s20-02','short-down-a','short-open-a',None),
 'O':('m-old-04','s1-02','long-down-a','long-open-a',{'F':'weapons-tools/staff'}),
 'K':('w-04','s2-01','long-down-a','long-open-a',None),
 'J':('w-10','s2-02','long-down-a','long-open-a',None),
 'T':('m-young-10','s17-02','long-down-a','long-open-a',None),
 'U':('m-mix-05','s17-03','long-down-a','long-open-a',{'F':'weapons-tools/spade'}),
 'X':('child-07','s20-00','short-down-a','short-open-a',None),
 'Z':('child-05','s20-01','short-down-a','short-open-a',None),
 'G1':('w-12','s4-04','long-down-a','long-open-a',{'B':'household/jug'}),
 'P1':('m-old-08','s15-04','long-down-a','long-open-a',None),
 'Q1':('m-old-11','s1-02','long-down-a','long-open-a',None),
 'R1':('m-old-13','s1-00','long-down-a','long-open-a',{'F':'weapons-tools/staff'})}
roles={k:v for k,v in roles.items() if k not in extra}
os.makedirs('cast',exist_ok=True)
sheet=Image.new('RGB',(1260,1200),'#b6b790')
for i,(id,(h,b,halo,gesture)) in enumerate(roles.items()):
 arms=dict(F=k.make_arm('F','arm2-long-down-a',b),B=k.make_arm('B','arm2-'+['wide-down-b','long-open-a','wide-fist-b'][gesture],b))
 im,info=k.render(h,b,halo=halo,arms=arms,scale=3.5,seed=5,info=True,hold={'B':'liturgy-passion/crozier'} if id=='B' else None)
 im.save('cast/'+id+'.png');json.dump(info,open('cast/'+id+'.json','w'))
 im.thumbnail((244,375));x=i%5*252;y=i//5*400;sheet.paste(im,(x+(252-im.width)//2,y),im);ImageDraw.Draw(sheet).text((x+120,y+375),id,fill='black')
for id,(h,b,ra,la,hold) in extra.items():
 arms=dict(F=k.make_arm('F','arm2-'+ra,b),B=k.make_arm('B','arm2-'+la,b))
 im,info=k.render(h,b,arms=arms,scale=3.5,seed=5,info=True,hold=hold)
 im.save('cast/'+id+'.png');json.dump(info,open('cast/'+id+'.json','w'))
sheet.save('cast.jpg',quality=92)
