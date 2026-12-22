"""спокойная стойка (82_08): стопы ближе, ноги разогнуты; ходьба: опорная нога разгибается"""
import sys,os; sys.path.insert(0,'/home/claude/vid'); os.chdir('/home/claude/mc')
from vr import *
M=json.load(open('clips.json')); G=[]
F=ground(retarget('82_08',.3,8.6,30)); o=fk(F); mid=(o['AL']+o['AR'])/2; mid=np.median(mid,axis=0); w=np.median(o['AL']-o['AR'],axis=0); print('стопы врозь',w)
tg={s:mid+(o['A'+s]-mid)*[.62,1,.7] for s in 'LR'}; F['r'][:,[0,2]]=mid[[0,2]]+(F['r'][:,[0,2]]-mid[[0,2]])*.8
for s,g in(('L',1),('R',-1)): F['ft'+s]=F['ft'+s]@Ro.from_euler('y',-6*g,degrees=True).as_matrix()
stretch(F,tg,'L',.985); hp=np.degrees(np.arcsin(F['h'][:,1,2].mean())); F['h']=F['h']@Ro.from_euler('x',hp+2,degrees=True).as_matrix()
e,m=best(F,150,len(F['r'])-32,28); X=loop(crop(F,0,m+28),28); ms=len(X['r'])/30*1000; X=rs(X,len(X['r'])//2); check('idle',X); M['idle']=pack(X,ms); G.append(X)
for k,f,a,b,lo,hi in(('walk','35_01',0,3,50,90),('brisk','07_12',.15,2.15,45,85)):
    F=ground(retarget(f,a,b,60,sm=1.6,headpitch=-7),treadmill=True); o=fk(F); d=[np.linalg.norm(o['A'+s]-o['H'+s],axis=1) for s in 'LR']
    low=[np.minimum(o['toe'+s][:,1],o['heel'+s][:,1]) for s in 'LR']; st=np.where(low[0]<low[1],d[0],d[1]); up=.988*88-np.percentile(st,85); print(k,'поднять на',round(up,2),'опорная',np.percentile(st,[15,50,85]).round(1))
    tg={s:o['A'+s] for s in 'LR'}; c=1/(1+np.exp((low[0]-low[1])*1.2)); ds=d[0]*c+d[1]*(1-c); F['r'][:,1]+=gaussian_filter1d(np.maximum(0,.993*88-ds)*.62,3,mode='nearest')
    o2=fk(F); ex=np.max([np.linalg.norm(tg[s]-o2['H'+s],axis=1)*(low[i]<6) for i,s in enumerate('LR')],axis=0); F['r'][:,1]-=gaussian_filter1d(np.maximum(0,ex-.995*88),4)
    for s in 'LR': ik(F,s,tg[s],'leg')
    b_=None
    for q in range(4,30,4):
        X=crop(F,q,len(F['r'])); e,m=best(X,lo,hi,8)
        if b_ is None or e<b_[0]: b_=(e,m,q)
    e,m,q=b_; X=rs(loop(crop(F,q,q+m+8),8),32); check(k,X); M[k]=pack(X,m/60*1000); G.append(X)
F=ground(retarget('144_32',.75,3.3,30,headpitch=-14)); z=F['h'][:,1,2]; pit=np.degrees(np.arcsin(np.clip(z,-1,1))); ex=gaussian_filter1d(np.maximum(0,-8-pit),3); F['h']=F['h']@Ro.from_rotvec(np.stack([-np.radians(ex),ex*0,ex*0],1)).as_matrix(); X=loop(F,16); ms=len(X['r'])/30*1000*1.7; X=rs(X,len(X['r'])//2); check('win',X); M['win']=pack(X,ms)
F=retarget('09_01',0,1.05,60,sm=1.2,headpitch=0); print('бег кадров',len(F['r'])); hp=np.degrees(np.arcsin(F['h'][:,1,2].mean())); F['h']=F['h']@Ro.from_euler('x',hp+4,degrees=True).as_matrix(); ground(F,treadmill=True,air=True); b_=None
for q in range(0,16,2):
    X=crop(F,q,len(F['r']))
    try: e,m=best(X,32,54,5)
    except ValueError: continue
    if b_ is None or e<b_[0]: b_=(e,m,q)
print('бег',b_); e,m,q=b_; X=rs(loop(crop(F,q,q+m+5),5),24); check('run',X); M['run']=pack(X,m/60*1000); G.append(X)
json.dump(M,open('clips.json','w')); stick('v4',G,yaw=-1.2)
