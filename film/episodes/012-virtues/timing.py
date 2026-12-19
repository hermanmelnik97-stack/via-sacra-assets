import json,numpy as np
from pathlib import Path
FPS=24
dur=list(json.load(open('vo/dur.json')).values());lead=.08
nf=[round((d+gap)*24) for d,gap in zip(dur,[0.4, 0.33, 0.33, 0.33, 0.33, 0.33, 0.2, 0.33, 0.33, 0.33, 0.33, 0.33, 1.0])]
starts=np.cumsum([0]+nf[:-1])/24
ratio=[1]*13
json.dump(dict(len=[n/24 for n in nf],voice=dur,lead=lead),open('timeline.json','w'))
pieces=[[[0, "Medieval Christian/theologians associated one"], [2.8, "choir of angels with miracles/and the natural world."]], [[0, "We're exploring the/nine traditional choirs."]], [[0, "We've met the/Seraphim, Cherubim,"], [1.93, "Thrones and Dominions."], [3.23, "Episode five is/about the Virtues."]], [[0, "In our previous episode,/we learned how the"], [2.26, "Dominions are associated/with directing other choirs."]], [[0, "Now we come to a/choir linked by"], [1.97, "theologians to the/execution of divine power."]], [[0, "Thomas Aquinas connects/angelic service"], [2.31, "with God's governance/of creation."]], [[0, "In this tradition,/the Virtues are"], [1.77, "associated with/the divine works"], [3.44, "expressed through/the created world,"]], [[0, "including miracles/performed by God's will."]], [[0, "Scripture provides/no detailed"], [1.67, "description of/their appearance."]], [[0, "Later artists/developed"], [1.4, "different visual/representations."]], [[0, "Together with the/Dominions and Powers,"], [2.0, "they form the middle triad/of the traditional hierarchy."]], [[0, "The next choir/is associated"], [1.77, "with restraining evil."]], [[0, "Follow for tomorrow's/episode: the Powers."]]]
def stamp(t):
 x=round(t*1000);return '%02d:%02d:%02d,%03d'%(x//3600000,x//60000%60,x//1000%60,x%1000)
sub=[]
for i,parts in enumerate(pieces):
 assert ' '.join(s.replace('/',' ') for _,s in parts)==json.load(open('lines.json'))[i]['text'],i
 for j,(t,s) in enumerate(parts):
  t0=starts[i]+(t+.04 if t else 0);t1=starts[i]+(parts[j+1][0]+.04 if j+1<len(parts) else nf[i]/FPS)
  sub.append(str(len(sub)+1)+'\n'+stamp(t0)+' --> '+stamp(t1)+'\n'+s.replace('/','\n')+'\n')
Path('captions.srt').write_text('\n'.join(sub))
if __name__=='__main__':print(sum(nf)/24,len(sub),starts)
