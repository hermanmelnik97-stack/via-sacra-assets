import os,sys,json
from PIL import Image,ImageDraw
sys.path.insert(0,'src/tools')
from assemble import Kit,ARM_K,ARM_ANCHOR
k=Kit()
for id,h,b,halo in [('Y','m-young-07','s1-00',1),('N','m-old-06','s10-00',1),('Q','m-old-08','s15-04',0),('F','m-old-06','s1-00',0),('E','w-13','s4-01',0),('M','m-young-03','s1-02',0),('R','m-mix-18','s17-00',0)]:
 arms=dict(F=k.make_arm('F','arm2-long-down-a',b),B=None)
 im,info=k.render(h,b,halo=halo,arms=arms,scale=3.5,seed=5,info=True)
 orig=json.load(open('cast/'+id+'.json')); ox,oy=[round(a-bb) for a,bb in zip(orig['feet'],info['feet'])]
 base=Image.new('RGBA',Image.open('cast/'+id+'.png').size);base.paste(im,(ox,oy))
 a=k.make_arm('B','arm2-long-open-a',b);m=k.arms[a['id']];H=info['H'];d=k.bodies[b];nx,ny=d['neck']
 px=orig['feet'][0]+(nx-d['w']/2)*3.5+a['x']*H;py=orig['feet'][1]+(ny-d['h'])*3.5+a['y']*H
 k0=ARM_K*H/m['ref']*a.get('s',1);p=k.tinted_arm(a['id'],k.shoulder_color(b))
 p=Image.merge('RGBA',[p.getchannel(i).point(lambda x:x*.8) for i in range(3)]+[p.getchannel(3)])
 arm=Image.new('RGBA',base.size);arm.paste(p.resize((int(m['w']*k0),int(m['h']*k0)),Image.Resampling.LANCZOS),(round(px-m['w']*k0*ARM_ANCHOR),round(py)))
 base.save('cast/'+id+'base.png');arm.save('cast/'+id+'arm.png');json.dump([px,py],open('cast/'+id+'joint.json','w'))
