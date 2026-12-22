"""Звук медитаций: восстановлено из чата «Медитации» (движок v3 и сигналы дыхания), без шума «воздуха»."""
import numpy as np, subprocess, re, sys, os
from scipy.signal import lfilter, butter, sosfilt, oaconvolve
SR=44100
MAJ=[[1,1.5,2,2.5,3],[1,1.3333,2,2.6667,3.3333]]; DREAM=[[1,1.5,2,2.4,3],[1,1.3333,2,2.4,3.2],[1,1.5,2.25,2.4,3]]
def ease(x): return .5-.5*np.cos(np.pi*np.clip(x,0,1))
def breath_env(t,p):
    i,h,o,h2=p; ph=np.mod(t,i+h+o+h2); b=np.zeros_like(t)
    m=ph<i; b[m]=ease(ph[m]/i); m=(ph>=i)&(ph<i+h); b[m]=1; m=(ph>=i+h)&(ph<i+h+o); b[m]=1-ease((ph[m]-i-h)/o); return b
def pulse_phase(t,f0,f1,T0,T1):
    ph=np.empty_like(t); a=t<=T0; ph[a]=f0*t[a]; b=(t>T0)&(t<=T1); d=t[b]-T0
    ph[b]=f0*T0+f0*d+(f1-f0)*d**2/(2*(T1-T0)); c=t>T1; ph[c]=f0*T0+(f0+f1)/2*(T1-T0)+f1*(t[c]-T1); return 2*np.pi*ph
def norm(s,l): return (l*s/np.abs(s).max()).astype(np.float32)
def bowl(f,dur,l,seed=0):
    r=np.random.default_rng(seed); t=np.arange(int(dur*SR))/SR; s=np.zeros_like(t)
    for k,a,tau in [(1,1,9),(2.71,.55,6),(5.15,.28,3.5),(8.43,.12,2)]:
        if f*k>9000: continue
        s+=a*np.exp(-t/tau)*(np.sin(2*np.pi*f*k*t+r.uniform(0,6))+.8*np.sin(2*np.pi*(f*k+r.uniform(.6,2.2))*t+r.uniform(0,6)))
    return norm(s*ease(t/.05)*ease((dur-t)/3),l)
def gong(f,dur,l):
    t=np.arange(int(dur*SR))/SR; s=sum(a*np.sin(2*np.pi*f*r*t+r) for r,a in [(1,1),(1.48,.45),(2.03,.35),(2.74,.2),(3.4,.12)])
    return norm(s*np.exp(-t*.3)*ease(t/.8)*ease((dur-t)/3),l)
def swell(fs,dur,l,att):
    t=np.arange(int(dur*SR))/SR; e=ease(t/att)*(1-ease((t-att)/(dur-att)))**.8
    return norm(sum(np.sin(2*np.pi*f*t+i)+.5*np.sin(2*np.pi*f*1.002*t+i+1) for i,f in enumerate(fs))*e,l)
def reverb_ir(rt=4.5):
    r=np.random.default_rng(1); n=int(rt*SR); t=np.arange(n)/SR; ir=r.standard_normal((n,2))*np.exp(-6.9*t/rt)[:,None]
    ir=np.vstack([np.zeros((int(.025*SR),2)),sosfilt(butter(2,5000,'low',fs=SR,output='sos'),ir,axis=0)]); return (ir/np.sqrt((ir**2).sum(0))).astype(np.float32)
class Track:
    def __init__(s,c): s.c=c; s.r=np.random.default_rng(int(re.sub(r'\D','',c['id']))); s.g=0.; s.z=np.zeros(1)
    def ph(s): c=s.c; i=c.get('intro',40); b=i+c['bm']*60; r=b+c['rm']*60; return i,b,r,r+c['outro']
    def segs(s,t):
        """[(root, carrier, weight)] — у «Чакр» и мантр тон меняется по центрам"""
        c=s.c
        if 'ch' not in c: return [(c['root'],c['car'],None)]
        i=s.ph()[0]; out=[]; n=len(c['ch'])
        for k,f in enumerate(c['ch']):
            a,b=i+k*c['seg'],i+(k+1)*c['seg']; w=(ease((t-a+3)/6) if k else 1.)*(1-ease((t-b+3)/6) if k<n-1 else 1.)
            if np.any(w>0): out.append((f/2 if f<300 else f/4,f,w*np.ones_like(t)))
        return out
    def block(s,s0,n):
        c=s.c; i,be,re_,D=s.ph(); t=(s0+np.arange(n))/SR; tb=np.clip(t-i,0,None); on=(t>=i)&(t<be); free=c['v']=='E'
        gon=ease((t-i)/4)*ease((be-t)/10)*on
        if 'gf' in c: gon=gon*(1-.75*ease((t-c['gf'][0])/(c['gf'][1]-c['gf'][0])))
        b=breath_env(tb,c['b']); master=ease(t/15)*ease((D-t)/(25 if c.get('end',1) else 60))*(1-c.get('dim',0)*ease((t-be)/60))
        pp=pulse_phase(t,c['p0'],c['p1'],*c['ramp']); dep=c.get('am',.22)*ease((t-20)/60); am=(1-dep)+dep*(.5-.5*np.cos(pp))
        ch=c.get('chords',MAJ); per=c.get('per',36.); k=np.floor(t/per).astype(int); xf=ease(((t%per)/per-.75)/.25)
        pL=np.zeros(n); pR=np.zeros(n); dl=np.zeros(n); dr=np.zeros(n); bL=np.zeros(n); bR=np.zeros(n); bl=.035*ease((t-15)/60)*ease((D-t-10)/60)*(1-.08*(.5+.5*np.cos(pp)))
        for root,car,w in s.segs(t):
            W=1. if w is None else w
            for ci,cd in enumerate(ch):
                wn=((k%len(ch)==ci)*(1-xf)+((k+1)%len(ch)==ci)*xf)*W
                if not np.any(wn): continue
                for vi,r in enumerate(cd):
                    lfo=(.75+.25*np.sin(2*np.pi*t/(17+vi*5.3)+vi))*wn/(1+vi*.35)
                    for d,pan in ((-.0018,.8),(0,.5),(.0021,.2)):
                        x=2*np.pi*root*r*(1+d)*t+vi; v=np.sin(x); v=v*(1+.44*np.cos(x))*lfo; pL+=v*pan; pR+=v*(1-pan)
            lo=max(root/2,40)
            for j,f in enumerate([lo,root,root*1.5]): dl+=W*.045/(j+1)*np.sin(2*np.pi*f*t); dr+=W*.045/(j+1)*np.sin(2*np.pi*(f+.15)*t+1)
            q=2*np.pi*car*t; lv=min(1,(500/car)**.5); bL+=W*lv*bl*np.sin(q-pp/2); bR+=W*lv*bl*np.sin(q+pp/2)
        pL*=.03*am; pR*=.03*am; gt=0
        if not free:
            gf=c.get('gh',196)*2**(7*b/12); a=s.g+np.cumsum(2*np.pi*gf/SR); s.g=a[-1]%(2*np.pi); gt=.055*gon*(.15+.85*np.sin(np.pi/2*b)**1.2)*(np.sin(a)+.25*np.sin(2*a))
        oc,s.z=lfilter([.03],[1,-.97],s.r.standard_normal(n),zi=s.z); fr=.45+.35*np.sin(2*np.pi*t/11.3+1)*np.sin(2*np.pi*t/23.7)+.2*np.sin(2*np.pi*t/7.1)
        o=oc/5*c.get('oc',.11)*(np.clip(fr,.05,1) if free else np.where(on,.15+.85*b**1.2,np.clip(fr,.05,1)))
        dry=np.stack([bL+gt+o+dl,bR+gt+o+dr],1)*master[:,None]; send=np.stack([pL,pR],1)*master[:,None]
        if 'mt' in c: # мантры: 30 с слушать, 96 с петь, 54 с тише
            u=np.mod(tb,c['seg']); q=np.where(on,1-.6*ease((u-126)/6)*ease((c['seg']-u)/6),1)[:,None]; dry*=q; send*=q
        return dry.astype(np.float32),send.astype(np.float32)
    def events(s):
        c=s.c; i,be,re_,D=s.ph(); p=c['b']; L=sum(p); root=s.segs(np.array([0.]))[0][0]; ev=[(2,gong(root,16,.1),1,.6),(9,bowl(root*2,22,.1,1),.6,1)]
        if c['v']=='A':
            until=min(be,c.get('until',be)); k=0; cache={}
            while i+(k+1)*L<=until+.01:
                c0=i+k*L; rt=s.segs(np.array([c0+1.]))[-1][0] if 'ch' in c else root
                if rt not in cache: cache[rt]=(swell([rt*3,rt*4.5],p[0]+.8,.045,1.),swell([rt*2,rt*3],p[2]+.8,.04,1.2))
                l=1-.8*float(ease((c0-c['gf'][0])/(c['gf'][1]-c['gf'][0]))) if 'gf' in c else 1
                ev+=[(c0,cache[rt][0]*l,.7,.5),(c0+p[0]+p[1],cache[rt][1]*l,.7,.5)]; k+=1
        if 'ch' in c:
            for k,f in enumerate(c['ch']):
                if k: ev.append((i+k*c['seg'],bowl(f if f<700 else f/2,20,.07,k),.6,1))
                if 'mt' in c: ev.append((i+k*c['seg']+30,bowl(f if f<700 else f/2,14,.04,k+20),.6,1))
        ev.append((be,bowl(root*2,22,.09,2),.6,1))
        if c.get('rb',1):
            t=be+45; j=3
            while t<re_-20: ev.append((t,bowl(root*2*s.r.choice([1,1.5,2]),20,.05,j),.5,1)); t+=s.r.uniform(50,75); j+=1
        if 'sig' in c: # трёхнотный сигнал осознанного сна
            q=np.concatenate([bowl(f,5,1,9)[:int(.55*SR)]*np.linspace(1,.3,int(.55*SR)) for f in (523.25,659.25,783.99)]); q=np.concatenate([q,np.zeros(10)]).astype(np.float32); t=c['sig0']
            while t<re_: ev.append((t,q*c['sigl'],.7,.8)); t+=c['sig']
        if c.get('end',1): ev+=[(re_,bowl(root*3,20,.08,99),.6,1),(D-18,gong(root,16,.09),1,.6)]
        return [(int(a*SR),x,d,e) for a,x,d,e in ev]
def render(c,out):
    T=Track(c); D=T.ph()[3]; N=int(D*SR); ir=reverb_ir(); ev=T.events(); hp=butter(4,30,'high',fs=SR,output='sos'); lp=butter(4,13000,'low',fs=SR,output='sos')
    zh=np.zeros((hp.shape[0],2,2)); zl=np.zeros((lp.shape[0],2,2)); tail=np.zeros((len(ir)-1,2),np.float32); raw=out+'.f32'; CH=SR*20
    with open(raw,'wb') as f:
        for s0 in range(0,N,CH):
            n=min(CH,N-s0); dry,send=T.block(s0,n)
            for i0,x,dl,sl in ev:
                a,b=max(i0,s0),min(i0+len(x),s0+n)
                if a<b: g=x[a-i0:b-i0][:,None]; dry[a-s0:b-s0]+=g*dl; send[a-s0:b-s0]+=g*sl
            rv=np.stack([oaconvolve(send[:,q],ir[:,q]) for q in (0,1)],1).astype(np.float32); m=min(len(tail),len(rv)); rv[:m]+=tail[:m]; tail=rv[n:].copy()
            y,zh=sosfilt(hp,dry+send*.45+rv[:n]*1.21,axis=0,zi=zh); y,zl=sosfilt(lp,y,axis=0,zi=zl); f.write(y.astype('<f4').tobytes())
    inp=['-f','f32le','-ar',str(SR),'-ac','2','-i',raw]; r=subprocess.run(['ffmpeg','-hide_banner','-nostats']+inp+['-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1]); g=min(c['lufs']-I,-2-P)
    subprocess.run(['ffmpeg','-v','error','-y']+inp+['-af',f'volume={g}dB','-c:a','aac','-b:a',c.get('br','48k'),'-movflags','+faststart','-vn',out],check=True); os.remove(raw); print(out,round(D/60,1),'мин',I,'->',c['lufs'],'пик',round(P+g,1),flush=True)
CH=[174,285,396,417,528,639,741,852,963]; MT=[174,396,417,528,639,741,852,963]
C={'01':dict(bm=6,rm=2.5,outro=60,b=[4,1,3,0],p0=10,p1=15,ramp=[60,300],car=528,root=132,gh=220,lufs=-20),
'02':dict(bm=10,rm=4,outro=50,b=[4,0,6,0],p0=12,p1=10,ramp=[60,240],car=432,root=108,am=.18,lufs=-20),
'04':dict(bm=7,rm=4,outro=50,b=[5,0,5,0],p0=40,p1=40,ramp=[60,61],car=963,root=120,gh=220,lufs=-20),
'05':dict(bm=8,rm=10,outro=80,b=[5,0,7,0],p0=10,p1=6,ramp=[60,480],car=936,root=117,chords=DREAM,per=44,lufs=-21),
'06':dict(bm=10,rm=4,outro=50,b=[5,0,5,0],p0=7.83,p1=7.83,ramp=[60,61],car=216,root=81,chords=DREAM,gh=174.6,lufs=-21),
'07':dict(bm=10,rm=15,outro=60,b=[4,0,8,0],p0=8,p1=2.5,ramp=[60,900],car=174,root=58,chords=[[1,1.5,2],[1,1.3333,2]],per=50,am=.16,gh=174.6,gf=[340,640],until=640,rb=0,dim=.5,end=0,lufs=-23),
'08':dict(bm=18,rm=4,outro=50,b=[4,0,6,0],p0=10,p1=7.83,ramp=[60,900],ch=CH,seg=120,lufs=-21),
'09':dict(bm=24,rm=3.5,outro=50,b=[4,0,8,0],p0=10,p1=7.83,ramp=[60,1200],ch=MT,seg=180,mt=1,lufs=-21),
's1':dict(bm=18,rm=.5,outro=50,b=[4,0,6,0],p0=10,p1=8,ramp=[60,900],car=432,root=108,am=.16,sig=60,sig0=70,sigl=.09,lufs=-22),
'bed':dict(intro=10,bm=22,rm=1,outro=30,b=[4,0,6,0],p0=10,p1=8,ramp=[60,600],car=216,root=81,chords=DREAM,per=44,am=.14,rb=0,end=0,lufs=-26)}
if __name__=='__main__':
    for a in sys.argv[1:]:
        k,v=(a[:-1],a[-1]) if a[-1] in 'AE' else (a,'E'); c=dict(C[k],id=k if k[0]=='0' else '7',v=v); render(c,f'/home/claude/med/out/{a}.mp4')
