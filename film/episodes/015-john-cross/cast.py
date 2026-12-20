import os, sys, json
sys.path[:0]=['src/tools','src/film']
from assemble import Kit
k=Kit()
# id: head, body, halo, front arm, back arm, hold
roles={
 'J': ('m-mix-11','s13-03',1,'long-down-a','long-down-a',None),
 'JB':('m-mix-11','s13-03',1,'long-down-a','long-open-a',{'B':'household/book-closed'}),
 'JC':('m-mix-11','s13-03',1,'long-down-a','long-open-a',{'B':'liturgy-passion/cross'}),
 'JW':('m-mix-11','s13-08',1,'long-down-a','long-open-a',{'B':'household/quill'}),
 'T': ('w-06','s10-04',1,'long-down-a','long-open-a',None),
 'M1':('m-young-11','s10-02',0,'long-down-a','long-open-a',{'F':'household/torch'}),
 'M2':('m-old-06','s11-01',0,'long-down-a','long-open-a',None),
 'M3':('m-old-08','s17-03',0,'long-down-a','long-open-a',{'F':'household/lantern'}),
}
os.makedirs('cast',exist_ok=True)
for id,(h,b,halo,fa,ba,hold) in roles.items():
 arms=dict(F=k.make_arm('F','arm2-'+fa,b),B=k.make_arm('B','arm2-'+ba,b))
 im,info=k.render(h,b,halo=halo,arms=arms,scale=3.5,seed=5,info=True,hold=hold)
 im.save('cast/'+id+'.png');json.dump(info,open('cast/'+id+'.json','w'))
