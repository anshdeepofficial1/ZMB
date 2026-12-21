import numpy as np, wave, subprocess, json
from pathlib import Path
from stories import beats
S=24000

def save(name,a):
    assert np.isfinite(a).all() and np.std(a)>.0001, name
    with wave.open('out/'+name+'.wav','wb') as w:
        w.setparams((1,2,S,0,'NONE',''))
        w.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())

def score(n,shots):
    rng=np.random.default_rng(71)
    bed=np.zeros(n); effects=np.zeros(n)
    def hit(track,start,hz,length,gain,noise=0):
        i=int(start*S)
        t=np.arange(max(0,min(n-i,int(length*S))))/S
        x=np.sin(2*np.pi*hz*t)+noise*rng.standard_normal(len(t))
        track[i:i+len(t)]+=gain*x*np.exp(-4*t/length)*np.minimum(1,t*180)
    for k,start in enumerate(np.arange(0,n/S,3.2)):
        root=[110,87.31,130.81,98][k%4]
        for j,r in enumerate([1,1.5,2,2.3784,3,2]):
            hit(bed,start+j*.4,root*r,3 if not j else 1.65,.068 if not j else .032)
    for a,b,scene,fx in shots:
        for j in range({'steps':3,'tick':5,'knock':2}.get(fx,1)):
            hz,d,v,z={'steps':(92,.19,.11,.35),'tick':(1300,.065,.08,.5),
                      'knock':(210,.24,.16,.17),'rail':(55,3,.075,.38),
                      'bell':(660,2,.085,0)}[fx]
            hit(effects,a+.08+j*.38,hz,d,v,z)
            if fx=='bell':hit(effects,a+.08,993,1.7,.045)
    save('music',bed);save('effects',effects)

def build(part,test):
    if not test:
        from kokoro import KPipeline
        pipe=KPipeline(lang_code='a',device='cpu',repo_id='hexgrad/Kokoro-82M')
    lines=[]
    for scene,speed,gap,fx,line in beats(part):
        if test:
            Path('line.txt').write_text(line)
            data=subprocess.check_output(['ffmpeg','-v','error','-f','lavfi','-i','flite=textfile=line.txt:voice=slt','-ar',str(S),'-f','s16le','-'])
            x=np.frombuffer(data,'<i2')/32768
            tokens=[(w,i*len(x)/len(line.split())) for i,w in enumerate(line.split())]
        else:
            chunks=[]; tokens=[]; pos=0
            for r in pipe(line,voice='am_michael',speed=speed,split_pattern=None):
                chunk=r.audio.detach().cpu().numpy().reshape(-1)
                for tok in r.tokens or []:
                    if tok.start_ts is not None and any(c.isalnum() for c in tok.text):
                        tokens.append((tok.text.strip(),pos+tok.start_ts*S))
                chunks.append(chunk);pos+=len(chunk)
            x=np.concatenate(chunks)
        if not tokens or not np.isfinite(x).all() or np.std(x)<.002: raise ValueError(line)
        lo,hi=np.flatnonzero(abs(x)>.008)[[0,-1]]
        lo=max(0,lo-1200);x=x[lo:hi+1800]
        lines.append((scene,gap,fx,x,[(w,max(0,p-lo)) for w,p in tokens]))
    ratio=sum(len(l[3]) for l in lines)/S/(64-sum(l[1] for l in lines))
    if not test and not .68<ratio<1.32: raise ValueError(f'Adjust script length {ratio}')
    shots=[]; words=[]; parts=[]; cursor=0
    for scene,gap,fx,x,tokens in lines:
        raw=subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(S),'-ac','1','-i','-','-af',f'atempo={ratio}','-f','f32le','-'],input=x.astype('<f4').tobytes())
        y=np.frombuffer(raw,'<f4')
        start=cursor/S
        ends=start+len(y)/S
        times=[start+min(len(y)-1,p*len(y)/len(x))/S for w,p in tokens]+[ends]
        if any(b<a for a,b in zip(times,times[1:])):raise ValueError('token order')
        words.append([(w,times[i],times[i+1]) for i,(w,p) in enumerate(tokens)])
        parts.extend([y*.105/max(.001,np.std(y)),np.zeros(round(gap*S))])
        cursor+=len(y)+len(parts[-1])
        shots.append((start,cursor/S,scene,fx))
    assert 60<=cursor/S<=70
    save('voice',np.concatenate(parts)); score(cursor,shots)
    Path('out/timing.json').write_text(json.dumps(dict(shots=shots,words=words,preview=test)))
    return shots,words
