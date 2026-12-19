"""One plan, one render. Reuses Via Sacra's learned Kit and studio artwork."""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, wave
from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]
W,H,FPS=1080,1920,24
POLICY=json.loads((ROOT/'film/studio/policy.json').read_text())
BORDERS='classic vine roses plumes mosaic braid pearls ivy diamonds laurel scroll'.split()
LAYOUTS='full plate portrait pair triptych wheel'.split()
CHOIRS='seraph cherub throne dominion virtue power principality archangel angel'.split()
GAPS={'hook':.75,'story':.28,'turn':.55,'cta':.9,'continue':.10}

def catalog():
    for folder in ('heads','bodies','creatures','props'):
        print(folder+': '+', '.join(str(p.relative_to(ROOT/'kit'/folder).with_suffix('')) for p in sorted((ROOT/'kit'/folder).rglob('*.png'))))
    print('layouts:', *LAYOUTS,'\nborders:',*BORDERS)

def normalize(plan):
    shots=plan['shots']; assert shots, 'No shots'
    cast=plan.get('cast',{})
    for i,s in enumerate(shots):
        assert s['text'].strip(),f'Empty shot {i+1}'
        s.setdefault('layout','full');s.setdefault('border','classic')
        s.setdefault('background','sky');s.setdefault('beat','story')
        assert s['layout'] in LAYOUTS and s['border'] in BORDERS and s['beat'] in GAPS
        s.setdefault('title','')
        s.setdefault('items',[])
        if s['layout']=='wheel': assert 1<=s['rank']<=9
        for it in s['items']:
            assert ('actor' in it) != ('asset' in it), 'Use actor or asset'
            if 'actor' in it: assert it['actor'] in cast
            else:
                p=Path(it['asset'])
                assert not p.is_absolute() and '..' not in p.parts
                assert p.name not in POLICY['excluded_props']
                assert (ROOT/'kit'/p.with_suffix('.png')).is_file(),it['asset']
    return shots

def timing(shots,durations):
    return [max(1,round((.08+d+s.get('pause',GAPS[s['beat']]))*FPS)) for s,d in zip(shots,durations,strict=True)]

def labels(text):
    import textwrap
    return textwrap.wrap(text, width=35, break_long_words=False, break_on_hyphens=False)

def call(*args,**kw):
    subprocess.run([str(x) for x in args],check=True,**kw)

def render(plan,source,out,preview):
    shots=normalize(plan)
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='via-',dir=out) as tmp:
        work=Path(tmp)
        for f in (ROOT/'film/studio').iterdir():
            if f.suffix in ('.py','.c','.json'): shutil.copyfile(f,work/f.name)
        (work/'src').symlink_to(ROOT,target_is_directory=True)
        for d in ('vo','art','cast'): (work/d).mkdir()
        (work/'timing.py').write_text('nf=[]\npieces=[]\n')
        (work/'layouts.json').write_text(json.dumps([[s['layout'],s['border']] for s in shots]))
        (work/'build.json').write_text('{}')
        lines=[{k:s[k] for k in ('text','speed','performance','clause_pause','sentence_pause','beat') if k in s} for s in shots]
        (work/'lines.json').write_text(json.dumps(lines))
        if not preview:
            if source:
                for i in range(len(shots)): shutil.copyfile(source/f'l{i}.wav',work/'vo'/f'l{i}.wav')
            else:
                call(sys.executable,work/'voice.py',Path(os.getenv('KOKORO_DIR',str(ROOT/'.models'))).resolve(),cwd=work)
            durations=[]
            for i in range(len(shots)):
                with wave.open(str(work/'vo'/f'l{i}.wav')) as wav: durations.append(wav.getnframes()/wav.getframerate())
            counts=timing(shots,durations)
            share=sum(n for s,n in zip(shots,counts) if s['layout']=='full')/sum(counts)
            if share<POLICY['min_fullscreen_share']: print(f'Art note: full-page runtime {share:.0%}; target >= {POLICY["min_fullscreen_share"]:.0%}.')
        else: counts=[24]*len(shots)
        call('gcc','-O3','-shared','-fPIC','-o',work/'blend.so',work/'blend.c','-lm')
        old=Path.cwd();os.chdir(work)
        sys.path.insert(0,str(work));sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'film'))
        try:
            from PIL import Image,ImageDraw,ImageOps
            import numpy as np
            import tex,paper,scene,frames
            from pages import sprig
            from assemble import Kit
            kit=Kit()
            ink=(49,28,21);red=(145,39,26);gold=(229,180,73);iv=(255,238,191);blue=(24,47,101)
            @lru_cache(maxsize=24)
            def bg(name):
                if name=='paper': a=paper.vellum(W,H,31)
                elif name=='gold': a=tex.gold_leaf(W,H,17,50)
                elif name=='sky': a=tex.sky(W,H,42,1970,100,0)
                elif name=='land': a=tex.land(W,H,980,'meadow',131)
                elif name=='sea': a=tex.sea(W,H,900,23)
                elif name=='interior': a=scene.paint_interior(W,H,1050,{},22)
                elif name in ('wine','jade','blue'): a=tex.pigment(np.full((H,W,3),{'wine':(106,30,38),'jade':(21,70,62),'blue':blue}[name],np.float32),31,.35)
                else: raise ValueError('Unknown background '+name)
                return Image.fromarray(np.uint8(a)).convert('RGBA')
            @lru_cache(maxsize=80)
            def asset(key):
                if key.startswith('@'):
                    f=plan['cast'][key[1:]]
                    if 'asset' in f:return asset(f['asset'])
                    arms={slot:kit.make_arm(slot,a,f['body']) for slot,a in f.get('arms',{}).items()}
                    im=kit.render(f['head'],f['body'],arms=arms or None,seed=f.get('seed',5),scale=3.5,halo=f.get('halo'),wings=f.get('wings'),hold=f.get('hold'))
                else: im=Image.open(ROOT/'kit'/Path(key).with_suffix('.png')).convert('RGBA')
                return im.crop(im.getbbox())
            def place(im,it):
                a=asset('@'+it['actor'] if 'actor' in it else it['asset'])
                if it.get('flip'):a=ImageOps.mirror(a)
                if it.get('gold'):
                    g=ImageOps.colorize(ImageOps.grayscale(a),'#351a12','#ffec99',mid='#d89a2f').convert('RGBA');g.putalpha(a.getchannel('A'));a=g
                h=round(it.get('h',700));w=round(h*a.width/a.height)
                if 'max_w' in it and w>it['max_w']: w=round(it['max_w']);h=round(w*a.height/a.width)
                a=a.resize((w,h),Image.Resampling.LANCZOS)
                if it.get('rot'):a=a.rotate(it['rot'],Image.Resampling.BICUBIC,expand=True)
                x,y=it.get('x',540),it.get('y',800)
                im.alpha_composite(a,(round(x-a.width/2),round(y-a.height*(1 if it.get('base') else .5))))
            def words(im,text,y,size,color=ink,face='fell',width=900):
                if not text:return
                d=ImageDraw.Draw(im);font=tex.font(face,size)
                while d.textlength(text,font=font)>width and size>14:size-=1;font=tex.font(face,size)
                d.text((540,y),text,font=font,fill=color,anchor='mm')
            def folio(s,caption):
                layout=s['layout'];im=bg(s['background']).copy()
                if layout=='wheel':
                    im=bg('wine').copy();d=ImageDraw.Draw(im)
                    rank=s['rank']; names=[n for n in CHOIRS if n!=CHOIRS[rank-1]]
                    import math
                    for j,n in enumerate(names):
                        x=540+350*math.sin(j*math.tau/8);y=850-350*math.cos(j*math.tau/8)
                        d.ellipse((x-118,y-118,x+118,y+118),fill=blue,outline=gold,width=8)
                        place(im,dict(asset='creatures/angels/'+n,x=x,y=y,h=182,max_w=182))
                    d.ellipse((350,660,730,1040),fill=blue,outline=gold,width=10)
                    place(im,dict(asset='creatures/angels/'+CHOIRS[rank-1],x=540,y=850,h=260,max_w=260))
                elif layout in ('portrait','pair','triptych'):
                    im=bg('paper').copy(); d=ImageDraw.Draw(im)
                    items=s.get('items',[]);r={'portrait':350,'pair':221,'triptych':150}[layout]
                    for j,it in enumerate(items):
                        x=(j+1)*W/(len(items)+1);y=850
                        a=asset('@'+it['actor'] if 'actor' in it else it['asset'])
                        if it.get('flip'):a=ImageOps.mirror(a)
                        d.ellipse((x-r,y-r,x+r,y+r),fill=blue,outline=gold,width=12)
                        if 'actor' in it and 'head' in plan['cast'][it['actor']]:
                            top=a.crop((0,0,a.width,max(1,round(.174*a.height)))).getchannel('A').getbbox()
                            scale=min(4.05*r/a.height,.97*r/(top[2]-top[0]))
                            pos=(round(x-scale*(top[0]+top[2])/2),round(y-.75*(r-18)-top[1]*scale))
                        else:
                            scale=min(1.55*r/a.width,1.55*r/a.height);pos=(round(x-a.width*scale/2),round(y-a.height*scale/2))
                        layer=Image.new('RGBA',im.size);layer.alpha_composite(a.resize((max(1,round(a.width*scale)),max(1,round(a.height*scale))),Image.Resampling.LANCZOS),pos)
                        mask=Image.new('L',im.size);ImageDraw.Draw(mask).ellipse((x-r+15,y-r+15,x+r-15,y+r-15),fill=255)
                        im.paste(Image.alpha_composite(im,layer),mask=mask)
                else:
                    for it in s['items']:place(im,it)
                    if layout=='plate':
                        page=bg('paper').copy(); pic=im.crop((0,0,1080,1490)).resize((850,1173),Image.Resampling.LANCZOS);page.paste(pic,(115,250));ImageDraw.Draw(page).rectangle((106,241,974,1432),outline=gold,width=9);im=page
                if layout in ('plate','portrait','pair','triptych'):
                    deco=sprig().rotate(90,expand=True).resize((750,92),Image.Resampling.LANCZOS);im.alpha_composite(deco,(165,1765))
                words(im,s['title'],200 if layout!='plate' else 150,93,red if layout in ('plate','portrait','pair','triptych') or s['background'] in ('paper','interior','gold') else gold,'uncial')
                paperband=bg('paper').crop((62,1495,1018,1798))
                im.paste(paperband,(62,1495));d=ImageDraw.Draw(im);d.rectangle((62,1495,1018,1798),outline=gold,width=5)
                ll=labels(caption)
                for j,l in enumerate(ll):words(im,l,1648+65*(j-(len(ll)-1)/2),65)
                ar=np.array(im.convert('RGB'))
                if s['border']=='classic':
                    bd=tex.border(W,H);from design import mix;mix(ar,bd)
                else:frames.apply(ar,s['border'])
                return Image.fromarray(ar)
            concat=[];srt=[];start=0;thumbs=[]
            for i,(s,n) in enumerate(zip(shots,counts)):
                # Text is broken into readable groups. The director may supply exact cues.
                if 'captions' in s: captions=s['captions']
                else:
                    ls=labels(s['text']);groups=[' '.join(ls[k:k+2]) for k in range(0,len(ls),2)]
                    total=sum(len(g.split()) for g in groups); spoken=0;captions=[]
                    fraction=1 if preview else min(1,durations[i]*FPS/n)
                    for g in groups:
                        captions.append({'text':g,'at':fraction*spoken/total});spoken+=len(g.split())
                thumb=folio(s,captions[0]['text']).resize((270,480));thumbs.append(thumb)
                if preview:
                    thumb.save(out/f'{i:02}.jpg');continue
                boundaries=[round(c['at']*n) for c in captions]+[n]
                for j,c in enumerate(captions):
                    count=boundaries[j+1]-boundaries[j]
                    if count<=0:continue
                    pic=work/f'{i:02}-{j}.png';folio(s,c['text']).save(pic)
                    seg=work/f'{i:02}-{j}.mp4'
                    call('ffmpeg','-v','error','-y','-loop','1','-framerate',FPS,'-i',pic,'-frames:v',count,'-c:v','libx264','-preset','veryfast','-threads','2','-pix_fmt','yuv420p',seg)
                    concat.append("file '"+str(seg)+"'")
                    def stamp(f):
                        ms=round(f/FPS*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
                    srt.append(f'{len(srt)+1}\n{stamp(start+boundaries[j])} --> {stamp(start+boundaries[j+1])}\n{c["text"]}\n')
                start+=n
            cols=min(5,len(thumbs));sheet=Image.new('RGB',(cols*270,((len(thumbs)+cols-1)//cols)*480),(35,25,20))
            for i,thumb in enumerate(thumbs):sheet.paste(thumb,((i%cols)*270,(i//cols)*480))
            sheet.save(out/'contact.jpg',quality=90)
            if preview:return
            import soundfile as sf
            sr=48000;track=np.zeros(round(sum(counts)/FPS*sr),np.float32);start=0
            for i,n in enumerate(counts):
                a,r=sf.read(work/'vo'/f'l{i}.wav')
                if a.ndim>1:a=a.mean(1)
                if r!=sr:a=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(work/"vo"/f"l{i}.wav"),"-ar",str(sr),"-ac","1","-f","f32le","-"]),dtype="<f4")
                onset=start+round(.08*sr);a=a[:len(track)-onset]
                track[onset:onset+len(a)]+=a
                start+=round(n/FPS*sr)
            if np.max(np.abs(track))<.005: raise ValueError('Narration is silent')
            sf.write(work/'voice.wav',track,sr)
            (work/'concat.txt').write_text('\n'.join(concat))
            name=plan.get('name','ViaSacra')
            if not re.fullmatch(r'[A-Za-z0-9_-]+',name):raise ValueError('name must be filename-safe')
            final=out/(name+'.mp4')
            call('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',work/'concat.txt','-i',work/'voice.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-ac','1','-ar','48000','-b:a','128k','-af','volume=3.55dB,alimiter=limit=0.82:level=false:latency=true','-movflags','+faststart',final)
            (out/(name+'.srt')).write_text('\n'.join(srt))
            call('ffmpeg','-v','error','-xerror','-i',final,'-f','null','-')
            print(final)
        finally:os.chdir(old)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',nargs='?',type=Path);p.add_argument('--catalog',action='store_true');p.add_argument('--preview',action='store_true');p.add_argument('--voice-dir',type=Path);p.add_argument('--out',type=Path,default=ROOT/'build/quick')
    a=p.parse_args()
    if a.catalog:catalog();return
    if not a.plan:p.error('Supply plan.json')
    render(json.loads(a.plan.read_text()),a.voice_dir.resolve() if a.voice_dir else None,a.out.resolve(),a.preview)
if __name__=='__main__':main()
