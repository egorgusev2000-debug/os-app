"""Движение из обычного видео -> скелет «Оси». Точки тела даёт ext.py, здесь: поворот к нам, сглаживание, кости, закрепление стоп, цикл."""
import sys; sys.path.insert(0,'/home/claude/mc')
from rt import *
SW=[0,4,5,6,1,2,3,8,7,10,9]+[x for a in range(11,33,2) for x in(a+1,a)]
def lm(i,a,b,sm=3.,sym=False,yawfix=None,flat=True):
    z=np.load(f'/home/claude/vid/{i}.npz'); f=float(z['fps']); L=z['L'].copy()
    L=gaussian_filter1d(L,sm,axis=0); A,Z=int(a*f),int(b*f)
    # куда человек смотрит в спокойной стойке: линия таза и плеч
    ref=L[int(2*f):int(8*f)].mean(0); h=(ref[23]-ref[24]) if yawfix is None else np.array([np.cos(yawfix),0,-np.sin(yawfix)]); 
    if yawfix is None: h=unit(ref[23]-ref[24])+0*h
    th=np.arctan2(h[2],h[0]); Y=Ro.from_euler('y',th).as_matrix(); L=L@Y.T
    # лёгкий наклон камеры: стоя, ось тела вертикальна
    r=ref@Y.T; up=unit((r[11]+r[12])/2-(r[27]+r[28])/2); 
    if flat: L=L@minrot(up,[0,1,0]).T
    L=L[A:Z]
    if sym: M=L[:,SW]*np.array([-1,1,1]); L=(L+M)/2
    return L,f
def bones(L,f,head=0,pel=.75,hand=None):
    F={}; g=lambda k:L[:,k]; H=(g(23)+g(24))/2; S=(g(11)+g(12))/2; tr=S-H; hx=unit(g(23)-g(24)); sx=unit(g(11)-g(12)); V=np.array([0,1.,0])
    def fr(up,x): y=unit(up); z=unit(np.cross(x,y)); return np.stack([np.cross(y,z),y,z],-1)
    T=fr(tr,sx); thm=unit(np.cross(hx,unit((g(25)+g(26))/2-H)+1e-6)); P=fr(unit(tr)*pel+V*(1-pel),hx)
    q0,q1=Ro.from_matrix(P),Ro.from_matrix(T); d=(q0.inv()*q1).as_rotvec(); F['p']=P; F['l']=(q0*Ro.from_rotvec(d*.42)).as_matrix(); F['t']=(q0*Ro.from_rotvec(d*1.06)).as_matrix()
    e=(g(7)+g(8))/2; hf=fr(np.cross(unit(g(0)-e),unit(g(7)-g(8))),g(7)-g(8)); ref=Ro.from_matrix(hf[:3]).mean() if head is None else None
    hp=np.degrees(np.arcsin(np.median(hf[:6,1,2]))); hq=Ro.from_matrix(hf)*Ro.from_euler('x',hp+head+3,degrees=True); d=(q1.inv()*hq).as_rotvec(); m=np.linalg.norm(d,axis=1,keepdims=True); d*=np.minimum(1,.9/np.maximum(m,1e-6)); F['n']=(q1*Ro.from_rotvec(d*.45)).as_matrix(); F['h']=(q1*Ro.from_rotvec(d*.95)).as_matrix()
    for s,o,G in(('L',0,1),('R',1,-1)):
        ua,fa=unit(g(13+o)-g(11+o)),unit(g(15+o)-g(13+o)); tz=T[:,:,2]
        b=fa-ua*(ua*fa).sum(-1,keepdims=True); lb=np.linalg.norm(b,axis=-1,keepdims=True); w=np.clip((lb-.2)/.3,0,1); F['ua'+s]=frame(-ua,unit(b+1e-9)*w+tz*(1-w)); bu=ua-fa*(ua*fa).sum(-1,keepdims=True); F['fa'+s]=frame(-fa,-unit(bu+1e-9)*w+tz*(1-w)); F['ha'+s]=F['fa'+s].copy()
        t,c=unit(g(25+o)-g(23+o)),unit(g(27+o)-g(25+o)); pz=P[:,:,2]; b=c-t*(c*t).sum(-1,keepdims=True); w=np.clip((np.linalg.norm(b,axis=-1,keepdims=True)-.25)/.3,0,1); F['th'+s]=frame(-t,-unit(b+1e-9)*w+pz*(1-w)); bt=t-c*(c*t).sum(-1,keepdims=True); F['sh'+s]=frame(-c,unit(bt+1e-9)*w+pz*(1-w))
        ft=unit(g(31+o)-g(29+o)); F['ft'+s]=frame(np.broadcast_to(V,ft.shape)-0*ft,ft); y=ft; x=unit(np.cross(np.broadcast_to(V,ft.shape),y)); F['ft'+s]=np.stack([x,np.cross(y,x),y],-1); F['ft'+s]=F['ft'+s]@Ro.from_euler('x',-0.,degrees=True).as_matrix()
        F['s'+s]=np.broadcast_to(np.array([17.*G,-4,1]),(len(L),3)).copy()
    F['r']=np.zeros((len(L),3)); F['sr']=f; return F
def hinge(F,kmin=4):
    """чуть согнутые колени и локти не «щёлкают»: ничего не меняем, только сглаживаем повороты"""
    for k in NAMES: F[k]=smoothR(F[k],2.)
    return F
def level(F,s,a,b):
    """стопа, стоящая на полу, лежит ровно: снимаем средний наклон, который даёт ракурс"""
    z=F['ft'+s][a:b,:,2].mean(0); pit=np.degrees(np.arcsin(np.clip(z[1]/np.linalg.norm(z),-1,1))); F['ft'+s]=F['ft'+s]@Ro.from_euler('x',pit,degrees=True).as_matrix()
def plant(F,w,at=None,flat=True,wide=None):
    """w: {'L':вес по кадрам,'R':..}: какая стопа стоит; корпус держим над ней, стопу закрепляем ИК"""
    n=len(F['r']); o=fk(F); W={s:np.broadcast_to(np.asarray(w[s],float),(n,)).copy() for s in 'LR'}; at=at or {}
    for s in 'LR':
        if s not in at: q=W[s]>.9; at[s]=np.median(o['A'+s][q],axis=0) if q.any() else None
    num=np.zeros((n,3)); den=np.zeros(n)
    for s in 'LR':
        if at[s] is None: continue
        num+=(np.array(at[s])*[1,0,1]-o['A'+s]*[1,0,1])*W[s][:,None]; den+=W[s]
    F['r']=gaussian_filter1d(num/np.maximum(den,1e-3)[:,None],2,axis=0)
    return at,W
def stick(name,Fs,N=16,yaw=-.9):
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(N*100,170*len(Fs)),'white'); d=ImageDraw.Draw(im)
    for r,F in enumerate(Fs):
        o=fk(F); n=len(F['r']); C7=F['r']+ap(F['p'],B['sb'])+ap(F['l'],[0,14,0])+ap(F['t'],[0,27,0]); hd=C7+ap(F['n'],[0,10,0])+ap(F['h'],[0,12,0]); no=hd+ap(F['h'],[0,0,12])
        for k in range(N):
            i=int(k*n/N); c,s=np.cos(yaw),np.sin(yaw); q=lambda v:(k*100+50+(c*v[i][0]+s*v[i][2])*.75,150+170*r-v[i][1]*.75)
            d.line([q(F['r']),q(C7),q(hd),q(no)],fill='black',width=3); d.line([(k*100,150+170*r),(k*100+100,150+170*r)],fill='#ddd')
            for s_,col in(('L',(210,60,20)),('R',(30,70,200))): d.line([q(C7),q(o['S'+s_]),q(o['E'+s_]),q(o['W'+s_]),q(o['T'+s_])],fill=col,width=3); d.line([q(F['r']),q(o['H'+s_]),q(o['K'+s_]),q(o['A'+s_])],fill=col,width=3); d.line([q(o['heel'+s_]),q(o['toe'+s_])],fill=col,width=3)
    im.save('/home/claude/walk/'+name+'.png')
def yawR(d,pitch=0): return (Ro.from_euler('y',d,degrees=True)*Ro.from_euler('x',pitch,degrees=True)).as_matrix()
def height(F):
    o=fk(F); low=np.minimum.reduce([o['toeL'][:,1],o['heelL'][:,1],o['toeR'][:,1],o['heelR'][:,1]])-3; F['r'][:,1]-=gaussian_filter1d(low,3)
def feet(F,spec,root,sm=3):
    """spec[s]=[(с,по,(x,y,z) или None,поворот стопы 3x3 или None),...] в долях цикла; root: {'L':вес,'R':вес} на какой ноге держится корпус"""
    n=len(F['r']); A0={s:fk(F)['A'+s] for s in 'LR'}
    # корпус над опорной стопой
    num=np.zeros((n,3)); den=0
    for s,w in root.items(): p=np.array([q[2] for q in spec[s] if q[2] is not None][0],float); num+=(p-A0[s])*w; den+=w
    F['r']=F['r']+gaussian_filter1d(num/den,2,axis=0); o=fk(F); tg={}
    for s in 'LR':
        p=o['A'+s]; idx=[];dl=[]; W=np.zeros(n)
        for a,b,pos,rot in spec[s]:
            i,j=int(a*n),max(int(a*n)+1,int(round(b*n))); md=np.median(p[i:j],axis=0); c=md if pos is None else np.where(np.isnan(np.array(pos,float)),md,np.array(pos,float)); idx+=range(i,j); dl+=list(c-p[i:j])
            if rot is not None: m=np.zeros(n); m[i:j]=1; m=np.clip(gaussian_filter1d(m,sm,mode='nearest')*1.0,0,1); q=Ro.from_matrix(F['ft'+s]); d=(q.inv()*Ro.from_matrix(np.broadcast_to(rot,(n,3,3)))).as_rotvec(); F['ft'+s]=(q*Ro.from_rotvec(d*m[:,None])).as_matrix()
        dl=np.array(dl); D=np.stack([np.interp(np.arange(n),idx,dl[:,c]) for c in range(3)],1); tg[s]=p+gaussian_filter1d(D,sm*.7,axis=0,mode='nearest')
        # стопа в воздухе не проходит сквозь пол
        for _ in range(3): R_=F['ft'+s]; low=np.minimum((tg[s]+ap(R_,B['toe']))[:,1],(tg[s]+ap(R_,B['heel']))[:,1])-3; tg[s][:,1]+=gaussian_filter1d(np.maximum(0,-low),1.5)*1.1
    return tg
def lean(F,k):
    """наклон корпуса глубже в k раз (съёмка немного сбоку его занижает)"""
    z=F['t'][:,:,1]; a=np.arctan2(z[:,2],z[:,1])*(k-1)
    for q in('p','l','t'): F[q]=np.einsum('nij,njk->nik',Ro.from_rotvec(np.stack([a,a*0,a*0],1)).as_matrix(),F[q])
def stretch(F,tg,main,full=.992):
    """стоя колено разгибается до конца (видео всегда показывает его чуть согнутым)"""
    o=fk(F); d=np.min([np.linalg.norm(tg[s]-o['H'+s],axis=1) for s in main],axis=0); top=np.percentile(d,92); up=full*88-top; w=np.clip((d-.80*top)/(.17*top),0,1); w=w*w*(3-2*w); F['r'][:,1]+=gaussian_filter1d(up*w,2.5)
    o=fk(F); d=np.max([np.linalg.norm(tg[s]-o['H'+s],axis=1) for s in main],axis=0); F['r'][:,1]-=gaussian_filter1d(np.maximum(0,d-full*88),1.5)
    for s in 'LR': ik(F,s,tg[s],'leg')
def hands2(F,x=6,straight=True,dz=0,lock=None):
    """обе руки на одном снаряде"""
    o=fk(F); W=(o['WL']+o['WR'])/2; W[:,0]=0; S=(o['SL']+o['SR'])/2
    if lock is not None: W=F['r']*0+ (o['SL']+o['SR'])/2+ap(F['t'],lock)
    for s,g in(('L',1),('R',-1)):
        t=W+[x*g,0,0]
        if straight: v=t-o['S'+s]; hx=v[:,0:1]; yz=unit(v*[0,1,1]); t=o['S'+s]+np.concatenate([hx,yz[:,1:]*np.sqrt(np.maximum(1,(.985*54)**2-hx**2))],1)
        t=gaussian_filter1d(t,1.5,axis=0); F['ua'+s]=frame(F['ua'+s][:,:,1],F['t'][:,:,2]*1.0+np.array([-.9*g if straight else 0,0,0])); F['fa'+s]=F['ua'+s].copy(); ik(F,s,t,'arm'); d=unit(t-fk(F)['E'+s]); F['ha'+s]=F['fa'+s].copy()
def hang(F,out=9,fwd=4,el=14):
    q=Ro.from_matrix(F['t']); up=Ro.from_matrix(np.broadcast_to(np.eye(3),F['t'].shape)); m=q*Ro.from_rotvec((q.inv()*up).as_rotvec()*.75)
    for s,g in(('L',1),('R',-1)): F['ua'+s]=(m*Ro.from_euler('zx',[out*g,-fwd],degrees=True)).as_matrix(); F['fa'+s]=F['ua'+s]@Ro.from_euler('x',-el,degrees=True).as_matrix(); F['ha'+s]=F['fa'+s].copy()
def done(name,F,k=8,n2=None,slow=1.,C=None):
    G=loop(F,k); ms=len(G['r'])/F['sr']*1000*slow; n2=n2 or max(16,int(ms/1000*11)); G=rs(G,n2); check(name,G); C[name]=pack(G,ms); return G
def mirror(L): return L[:,SW]*np.array([-1,1,1])

def knees(F,a):
    """колени в стороны, по направлению носков"""
    for s,g in(('L',1),('R',-1)):
        for b in('th','sh'): F[b+s]=yawR(a*g)@F[b+s]
