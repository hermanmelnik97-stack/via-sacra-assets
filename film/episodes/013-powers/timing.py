import json,numpy as np
from pathlib import Path
FPS=24
dur=list(json.load(open('vo/dur.json')).values());lead=.08
nf=[round((d+gap)*24) for d,gap in zip(dur,[0.4, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 1.0])]
starts=np.cumsum([0]+nf[:-1])/24
ratio=[1]*14
json.dump(dict(len=[n/24 for n in nf],voice=dur,lead=lead),open('timeline.json','w'))
pieces=[[[0, "An angel in armor, a/demon chained at its feet."]], [[0, "In Christian/tradition,"], [1.41, "that is the work of/one choir of angels."]], [[0, "We're exploring the/nine traditional choirs."]], [[0, "We've met the/Seraphim, Cherubim,"], [1.94, "Thrones, Dominions/and Virtues."], [3.76, "Episode six is/about the Powers."]], [[0, "Paul lists powers/among the invisible"], [1.95, "things created/through Christ."]], [[0, "In another letter,/he warns that our"], [1.77, "struggle is against/principalities and powers."]], [[0, "The same word can/name angels who"], [1.85, "serve God and spirits/who oppose him."]], [[0, "In the classic hierarchy,/the Powers complete"], [2.39, "the middle triad, after/the Dominions and Virtues."]], [[0, "Thomas Aquinas/says they order how"], [1.84, "God's commands are/carried out by others."]], [[0, "Following Pope/Gregory the Great,"], [1.84, "he adds that they/restrain evil spirits,"], [4.06, "as earthly rulers/restrain wrongdoers."]], [[0, "Scripture does not/describe their appearance."]], [[0, "In a medieval/mosaic in Venice,"], [1.8, "the Powers stand/over a chained devil."]], [[0, "The next choir/is associated"], [1.74, "with nations/and rulers."]], [[0, "Follow for tomorrow's/episode: the Principalities."]]]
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
