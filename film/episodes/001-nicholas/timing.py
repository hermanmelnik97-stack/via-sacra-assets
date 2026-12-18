import json,re,numpy as np
from pathlib import Path
FPS=24
dur=list(json.load(open('vo/dur.json')).values());lead=.085
nf=[round((d+gap*.71)*FPS) for d,gap in zip(dur,[.32,.53,.42,.41,.69,.52,.45,.37,.75,.50,.29,.30,.41,.66,.42,.60,.71,.50,.36,1.56])]
starts=np.cumsum([0]+nf[:-1])/FPS
json.dump(dict(len=[n/FPS for n in nf],voice=dur,lead=lead),open('timeline.json','w'))
pieces=[
[(0,'Do you know why/Santa Claus'),(1.48,'brings presents at night,'),(2.98,'while everyone is asleep?')],
[(0,'It all began with the story'),(1.72,'of three young women'),(2.94,'who dreamed/of getting married.')],
[(0,'Nicholas was born/into a wealthy family'),(2.57,'in what is now Turkey.')],
[(0,'According to/Church tradition,'),(1.72,'he lost his parents/at an early age,'),(4.15,'inherited a great fortune,'),(6.13,'and decided to use his wealth/to help the poor.')],
[(0,'He later became/bishop of Myra.')],
[(0,'According to/an old legend,'),(1.66,'a family in the town'),(3.21,'where Saint Nicholas lived'),(4.64,'lost almost everything/they owned.')],
[(0,'At the time, a young woman'),(1.82,'usually needed a dowry/to get married.')],
[(0,'The father of three daughters'),(1.67,'was so poor'),(2.81,'that he could provide/a dowry for none of them.')],
[(0,'In desperation, he even/considered sending'),(2.54,'his daughters/into prostitution.')],
[(0,'When Nicholas heard/about this,'),(1.64,'he waited until nightfall'),(3.5,'and secretly tossed'),(4.78,'a bag of gold/into their home.')],
[(0,'Soon, the eldest daughter'),(1.61,'was able to get married.')],
[(0,'Then Nicholas helped/the middle sister.')],
[(0,'When he brought gold/for the youngest,'),(1.9,'their father finally caught'),(3.48,'his mysterious benefactor.')],
[(0,'Nicholas asked him/to tell no one about it.')],
[(0,'That is why old images/of the saint'),(2.19,'sometimes show/three golden balls.')],
[(0,'Behind each one'),(1.19,'is the story/of a young woman'),(3.2,'who was given the chance'),(4.49,'to start a new life.')],
[(0,'Centuries later,'),(1.12,'the legends of his secret gifts'),(3.15,'helped form the/Christmas tradition'),(5.25,'of Santa Claus.')],
[(0,'This is the first episode'),(1.55,'of our encyclopedia'),(3.12,'of one hundred saints.')],
[(0,'If you have a Nick, Nicholas,'),(1.69,'Nicole, Nicolas, or Nico'),(3.51,'in your life,'),(4.22,'send them this story.')],
[(0,'All these names/share a common origin.')]]
ratio=[a/b for a,b in zip(dur,json.load(open('old.json')).values())]
pieces=[[(ss*ratio[i],s) for ss,s in row] for i,row in enumerate(pieces)]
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
