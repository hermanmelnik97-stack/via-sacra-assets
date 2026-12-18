from timing import *
import soundfile as sf
sr=24000;n=sum(nf)*1000;vo=np.zeros(n);pad=np.zeros(n);bells=np.zeros(n);lute=np.zeros(n);foley=np.zeros(n)
rng=np.random.default_rng(16)
for i,s in enumerate(starts):
 a,_=sf.read(f'vo/l{i}.wav');start=round((s+lead)*sr);vo[start:start+len(a)]+=a
def env(t,atk,rel):return np.clip(t/atk,0,1)*np.clip((t[-1]-t)/rel,0,1)
def hz(m):return 440*2**((m-69)/12)
def note(ch,when,length,midi,v,kind='bell'):
 p=round(when*sr);t=np.arange(min(n-p,round(length*sr)))/sr
 if not len(t):return
 f=hz(midi);w=2*np.pi*f*t
 if kind=='bell':
  x=sum(a*np.sin(w*r)*np.exp(-t*(1+.4*r)) for r,a in [(1,.8),(2.005,.34),(2.76,.14),(4.13,.08),(5.4,.036)])
  x*=env(t,.009,.2)
 elif kind=='lute':
  x=sum(a*np.sin(w*r+.5)*np.exp(-t*(1.9+.78*r)) for r,a in [(1,.74),(2,.34),(3.001,.18),(4.004,.14),(5.01,.04),(6.018,.04)])
  x*=env(t,.006,.22)
 else:
  w=w+.023*np.sin(2*np.pi*4.8*t);x=sum(a*np.sin(w*r+r) for r,a in [(1,.83),(2,.34),(3,.105),(4,.035)])*env(t,1.42,1.58)*(.94+.05*np.sin(t*3))
 ch[p:p+len(t)]+=x*v
# D dorian organ and a repeated three-note motif
harm=[(50,57,62,65),(48,55,60,64),(46,53,62,65),(50,57,62,65),(43,50,59,62),(45,52,60,64),(50,57,62,65),(48,55,60,64),(46,53,57,62),(43,50,58,62),(45,52,57,64),(50,57,62,65),(48,55,60,64),(50,57,62,65),(46,53,62,65),(48,55,60,64),(50,57,62,66),(43,50,59,62),(45,52,57,64),(50,57,62,66)]
for j,s in enumerate(starts):
 if j in [8,13]:continue
 chord=harm[j] if j!=18 else harm[-1]
 for k,m in enumerate(chord):note(pad,max(0,s-.45),nf[j]/24+1.65,m,.0105 if k<3 else .006,'organ')
 if j in [0,1,2,3,5,6,7,9,10,11,12,14,15,16,17,18,19]:
  for k,key in enumerate([0,2,3,1,2,3,1,2,0]):
   if k*.44>=nf[j]/24-.38:break
   note(lute,s+.12+k*.44,2.1,chord[key]+(12 if key<2 else 12),.015 if k%3 else .026,'lute')
for i,pos,notes in [(0,.07,[74,81]),(3,2.52,[74,81,86]),(4,.3,[76,81]),(6,.05,[74]),(6,1.27,[81]),(6,2.4,[86]),(10,.62,[86]),(11,.13,[74,81]),(14,3,[81,86]),(17,.44,[79,84]),(18,.02,[74,81,86])]:
 for k,m in enumerate(notes):note(bells,starts[i]+pos*ratio[i]+.30*k,3.7,m,.033/(1+.38*k))
for i,s in [(3,.16),(7,3.35),(9,.42),(10,.43),(17,.08)]:
 ix=int((starts[i]+s*ratio[i])*sr);tt=np.arange(sr//2)/sr
 a=np.convolve(rng.normal(size=len(tt)),np.ones(17)/17,'same')
 foley[ix:ix+len(tt)]+=.039*np.sin(2*np.pi*tt)**2*a
note(pad,starts[7]+1.25,2.65,38,.037,"organ")
# smooth sidechain and cathedral tail
levels=np.sqrt((vo.reshape(-1,240)**2).mean(axis=1)) if n%240==0 else np.sqrt((np.pad(vo,(0,240-n%240)).reshape(-1,240)**2).mean(axis=1))
duck=1-.39*np.clip(np.repeat(np.convolve(levels,np.ones(28)/28,'same'),240)[:n]*14,0,1)
st=[]
for side in [-1,1]:
 bed=pad*.94+bells+lute*(1+side*.12)+foley
 for delay,gain in [(.068,.14),(.126,.11),(.207,.073),(.361,.041),(.462,.028)]:
  skip=int((delay+side*.007)*sr);bed[skip:]+=gain*bed[:-skip]
 bed[-sr*2:]*=np.linspace(1.,0,sr*2)**1.4
 st.append(.91*vo+bed*duck)
mix=np.stack(st,axis=1)
print(np.max(abs(mix)),np.mean(vo**2)**.5,np.mean((mix[:,0]-.91*vo)**2)**.5)
sf.write('mix.wav',mix,sr,subtype='FLOAT')
