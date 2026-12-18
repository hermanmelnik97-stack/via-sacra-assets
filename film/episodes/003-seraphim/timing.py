import json,numpy as np
from pathlib import Path
FPS=24
dur=list(json.load(open('vo/dur.json')).values());lead=.08
nf=[round((d+gap)*24) for d,gap in zip(dur,[.17,.23,.39,.33,.23,.18,.27,.39,.23,.18,.22,.46,.25,.29,.39,.24,.46,.25,.97])]
starts=np.cumsum([0]+nf[:-1])/24
ratio=[1]*19
json.dump(dict(len=[n/24 for n in nf],voice=dur,lead=lead),open('timeline.json','w'))
pieces=[
[(0,'Picture an angel/with six wings.')],
[(0,'Four of them/are being used'),(1.48,'to cover its own/face and feet.')],
[(0,'Why would a heavenly/creature do that?')],
[(0,'The first of the nine/traditional angelic orders:'),(2.77,'the Seraphim.')],
[(0,'In the Book of Isaiah,'),(1.36,'the prophet sees God'),(2.44,'enthroned in a/heavenly temple.')],
[(0,'Above him are beings/with six wings.')],
[(0,'Two cover their faces,'),(1.26,'two cover their feet,'),(2.39,'and two are used to fly.')],
[(0,'When they praise God,'),(1.3,'the very foundations/of the temple shake,'),(3.36,'and smoke fills the room.')],
[(0,'Isaiah is terrified'),(1.45,'because he feels unworthy/to stand there.')],
[(0,'One of the Seraphim/flies toward him'),(2,'carrying a burning coal/from the altar.')],
[(0,'It touches his lips.')],
[(0,'In the vision,/his guilt is removed.')],
[(0,'Their name is traditionally/connected with burning.')],
[(0,'Their covered faces'),(1.28,'suggest reverence/before God.')],
[(0,'Medieval theologians'),(1.63,'associated their service'),(2.98,'with the fire of divine love.')],
[(0,'In the traditional hierarchy'),(1.61,'they stand closest to God.')],
[(0,'Scripture assigns them'),(1.4,'no specific nation/or earthly territory.')],
[(0,'Tomorrow: the Cherubim,'),(1.74,'the angels who guarded/the Garden of Eden.')],
[(0,'Follow for all nine.')]]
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
