import json,numpy as np
from pathlib import Path
FPS=24
dur=list(json.load(open('vo/dur.json')).values());lead=.08
gaps=[0.4,0.35,0.35,0.3,0.15,0.4,0.35,0.45,0.45,0.35,0.5,0.35,0.5,1.1]
nf=[round((d+gap)*FPS) for d,gap in zip(dur,gaps)]
starts=np.cumsum([0]+nf[:-1])/FPS
json.dump(dict(len=[n/FPS for n in nf],voice=dur,lead=lead),open('timeline.json','w'))
caps=["You've probably heard the phrase/dark night of the soul.",
"The Christian writer who made it famous|was once imprisoned/by his own fellow monks.",
"His name was/John of the Cross.",
"He was a Spanish/Carmelite friar|who worked alongside/Teresa of Ávila|to reform their/religious order.",
"The reforms caused/such fierce disagreements|that in 1577/his fellow Carmelites|took him captive",
"and imprisoned him/in a monastery in Toledo.",
"During the months/he spent there,|John began composing poetry|about the soul seeking God.",
"One of his major works,|the Spiritual Canticle,|took shape in captivity.",
"In August 1578/he managed to escape.",
"He continued writing,|and the image of the dark night|became central to his/spiritual teaching.",
"For John, a period when/faith feels difficult|can also be part of a deeper/journey toward God.",
"Today you can recognize him in art|by his Carmelite habit,/a book, or a cross.",
"His feast is/December fourteenth.",
"Know a John, Juan,|or someone going through/a difficult season in their faith?|Send them his story."]
pieces=[]
for i,c in enumerate(caps):
 parts=c.split('|');tot=sum(len(p) for p in parts);acc=0;row=[]
 for p in parts:
  row.append([round(acc/tot*dur[i]+(lead if acc else 0),2) if acc else 0,p]);acc+=len(p)
 pieces.append(row)
def stamp(t):
 x=round(t*1000);return '%02d:%02d:%02d,%03d'%(x//3600000,x//60000%60,x//1000%60,x%1000)
sub=[]
for i,parts in enumerate(pieces):
 assert ' '.join(s.replace('/',' ') for _,s in parts)==json.load(open('lines.json'))[i]['text'],i
 for j,(t,s) in enumerate(parts):
  t0=starts[i]+(t+.04 if t else 0);t1=starts[i]+(parts[j+1][0]+.04 if j+1<len(parts) else nf[i]/FPS)
  sub.append(str(len(sub)+1)+'\n'+stamp(t0)+' --> '+stamp(t1)+'\n'+s.replace('/','\n')+'\n')
Path('captions.srt').write_text('\n'.join(sub))
if __name__=='__main__':print(sum(nf)/24,len(sub))
