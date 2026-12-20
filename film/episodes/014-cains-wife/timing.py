import json,numpy as np
from pathlib import Path
FPS=24
dur=list(json.load(open('vo/dur.json')).values());lead=.08
nf=[round((d+gap)*FPS) for d,gap in zip(dur,[0.35, 0.28, 0.15, 0.45, 0.55, 0.35, 0.3, 0.35, 0.6, 0.3, 0.45, 0.3, 0.35, 0.45, 0.35, 0.12, 0.45, 0.25, 0.6, 0.2, 1.0])]
starts=np.cumsum([0]+nf[:-1])/FPS
ratio=[1]*21
json.dump(dict(len=[n/FPS for n in nf],voice=dur,lead=lead),open('timeline.json','w'))
pieces=[[[0, "Adam and Eve were the/first people on Earth."]], [[0, "They had Cain/and Abel."]], [[0, "Cain kills his brother,/leaves his family,"]], [[0, "and a few lines later/the Bible tells us"], [2.2, "that he has a wife."]], [[0, "Wait."], [0.52, "Where did she/come from?"]], [[0, "The answer is hidden"], [1.25, "in the next chapter/of Genesis."]], [[0, "After Abel’s death,"], [1.11, "Adam and Eve had/another son named Seth."]], [[0, "And after/Seth was born,"], [1.32, "Adam lived for another/eight hundred years."]], [[0, "Eight hundred."]], [[0, "According to Genesis,"], [1.25, "Adam lived for a total"], [2.5, "of nine hundred/and thirty years."]], [[0, "The Bible never tells us/how long Eve lived."]], [[0, "During those/centuries,"], [1.18, "Adam and Eve had other/sons and daughters."]], [[0, "Their children had/families of their own,"], [2.35, "followed by new generations/the Bible never names."]], [[0, "So by the time/Cain had a wife,"], [1.71, "Adam and Eve’s family/could already have grown"], [4.0, "into an entire society."]], [[0, "According to the traditional/literal interpretation,"], [2.73, "Cain’s wife may have/been his sister,"], [4.69, "niece, or another/close relative."]], [[0, "This could also explain/why Cain feared"], [1.9, "that someone would find/and kill him"], [3.4, "after his banishment,"]], [[0, "and how he later/built a city."]], [[0, "Cain’s wife did not/appear from nowhere."]], [[0, "She belonged to/the enormous family"], [1.79, "that had grown/during the centuries"], [3.57, "between the opening/chapters of Genesis."]], [[0, "And if Adam living for"], [1.2, "nine hundred and thirty years"], [2.75, "just broke your brain,"], [3.7, "follow us."]], [[0, "In the next episode,"], [1.15, "we’ll explain why"], [2.0, "the first people in the Bible/lived for centuries."]]]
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
