import json,numpy as np
from pathlib import Path
FPS=24
dur=list(json.load(open('vo/dur.json')).values());lead=.08
nf=[round((d+gap)*24) for d,gap in zip(dur,[0.4, 0.33, 0.33, 0.33, 0.2, 0.33, 0.33, 0.33, 0.2, 0.33, 0.33, 0.33, 1.0])]
starts=np.cumsum([0]+nf[:-1])/24
ratio=[1]*13
json.dump(dict(len=[n/24 for n in nf],voice=dur,lead=lead),open('timeline.json','w'))
pieces=[[[0, "If the angels form a/vast heavenly hierarchy,"], [2.64, "who assigns duties/to the other angels?"]], [[0, "We're exploring the/nine traditional choirs."]], [[0, "We've already/met the Seraphim,"], [1.71, "Cherubim and Thrones."], [2.89, "Episode four is/about the Dominions."]], [[0, "We now enter the/second triad."]], [[0, "In medieval theology,/the highest three choirs"], [2.56, "relate especially to/contemplation of God,"]], [[0, "while the middle/three participate"], [1.78, "in the ordering/of creation."]], [[0, "Thomas Aquinas associated/the Dominions with"], [2.47, "directing what other/heavenly powers are to do."]], [[0, "Imagine a choir/concerned with"], [1.79, "the coordination/of divine service."]], [[0, "Scripture gives/no detailed"], [1.47, "description of/their appearance,"]], [[0, "so artists have/used different"], [1.62, "symbols of dignity/and authority."]], [[0, "Their relation to/earthly affairs in"], [1.87, "this theological/system is chiefly"], [3.64, "through the order/of the other choirs."]], [[0, "The next choir was even/associated with miracles."]], [[0, "Follow for tomorrow's/episode: the Virtues."]]]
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
