import json,re,numpy as np
from pathlib import Path
FPS=24
dur=list(json.load(open('vo/dur.json')).values());lead=.08
nf=[round((d+gap)*FPS) for d,gap in zip(dur,[.30,.25,.43,.28,.50,.23,.30,.45,.53,.27,.25,.38,.48,.41,.21,.97])]
starts=np.cumsum([0]+nf[:-1])/FPS
json.dump(dict(len=[n/FPS for n in nf],voice=dur,lead=lead),open('timeline.json','w'))
pieces=[
[(0,'If you asked/a thousand people'),(1.48,'to draw Adam and Eve'),(3.05,'in the Garden of Eden,'),(4.38,'most would probably/draw an apple.')],
[(0,'But open the Book of Genesis'),(1.92,'and try to find/the word apple.')],
[(0,'It never appears'),(1.22,'in the story of the Fall.')],
[(0,'The Bible only mentions'),(1.45,'the fruit of the tree'),(2.71,'of the knowledge/of good and evil.')],
[(0,'What it looked like/is unknown.')],
[(0,'So for centuries,'),(1.2,'people imagined it'),(2.45,'in very different ways.')],
[(0,'Some thought it was a fig;'),(1.51,'others suggested grapes.')],
[(0,'Even Michelangelo,'),(1.45,'when painting/the Sistine Chapel,'),(3.36,'depicted a tree/with fig leaves.')],
[(0,'So where did the apple/come from?')],
[(0,'Researcher/Azzan Yadin-Israel'),(2.04,'studied hundreds/of depictions of the Fall'),(4.44,'and discovered/a curious pattern.')],
[(0,'The apple began appearing/in French art'),(2.27,'around the twelfth century,'),(3.79,'then gradually spread/across Europe.')],
[(0,'One of his hypotheses'),(1.37,'connects this to a change'),(3.06,'in the meaning/of an Old French word'),(5.43,'that once could refer/to fruit in general.')],
[(0,'So an image that seems'),(1.93,'like an obvious part/of the biblical story today'),(4.54,'was largely shaped'),(5.96,'by medieval art.')],
[(0,'And do you know where'),(1.43,"Adam and Eve's son/found his wife?")],
[(0,'Follow us.')],
[(0,"That's one of our next"),(1.62,'mysteries of Christianity.')]]
old=list(json.load(open('old.json')).values())
ratio=[d/o for d,o in zip(dur,old)]
pieces=[[(ss*ratio[i],s) for ss,s in row] for i,row in enumerate(pieces)]
pieces[2]=[(0,'It never appears/in the story of the Fall.')]
pieces[5]=[(0,'So for centuries,'),(.86,'people imagined it/in very different ways.')]
pieces[6][1]=(1.18,pieces[6][1][1])
pieces[15]=[(0,"That's one of our next/mysteries of Christianity.")]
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
