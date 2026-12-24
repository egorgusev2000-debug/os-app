import pickle,numpy as np,re,json
P=pickle.load(open('/home/claude/anat/all.pkl','rb')); sk={k:np.array(v,float) for k,v in json.load(open('/home/claude/anat/sk.json')).items() if isinstance(v,list) and len(v) in(3,9)}
B=np.load('/home/claude/anat/__B.npz'); MP=B['P'].reshape(-1,3); MN=B['N'].reshape(-1,3); BI=B['BI'].reshape(-1,4).astype(int); BW=B['BW'].reshape(-1,4)
W=np.zeros((len(MP),17)); 
for k in range(4): np.add.at(W,(np.arange(len(MP)),BI[:,k]),BW[:,k])
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
bone=lambda n:[v*100 for k,(v,f) in P.items() if k.split('#')[0]==n][0]
# --- исходные суставы (левая сторона, см)
H=bone('Left humerus'); F=bone('Left femur'); T=bone('Left tibia'); Ta=bone('Left talus'); U=bone('Left ulna'); R=bone('Left radius'); M3=bone('Left third metacarpal bone')
cen=lambda v,lo,hi,ax=1:v[(v[:,ax]>=lo)&(v[:,ax]<=hi)].mean(0)
hd=H[H[:,1]>138.0]; sS=np.array([hd[:,0].min()+2.4,139.0,-2.2]); sE=cen(H,110.7,113.0); sW=(cen(U,88.3,89.6)+cen(R,88.4,89.8))/2; sH=F[(F[:,0]<9.5)&(F[:,1]>86.5)].mean(0); sK=cen(F,44.6,48.0); sA=Ta.mean(0)+[0,.8,0]
print('src',dict(S=sS.round(1),E=sE.round(1),W=sW.round(1),H=sH.round(1),K=sK.round(1),A=sA.round(1)))
tS,tE,tW,tH,tK,tA=[sk[k] for k in('SL','EL','WL','HL','KL','AL')]
n=lambda a:a/np.linalg.norm(a)
def frame(a,b,front): y=n(a-b); x=n(np.cross(y,front)); return np.stack([x,y,np.cross(x,y)],1)
mc=lambda k:sk[k].reshape(3,3)[:,2]
fr=dict(ua=(sS,sE,[0,0,1],tS,tE,mc('FuL')),fa=(sE,sW,[0,0,1],tE,tW,mc('FfL')),th=(sH,sK,[0,0,1],tH,tK,mc('FthL')),sh=(sK,sA,[0,0,1],tK,tA,mc('FshL')))
# ладонь: нормали кистей, скручивание предплечья
hb=np.vstack([v*100 for k,(v,f) in P.items() if re.search('Left .*(metacarpal|phalanx of left)',k) and 'foot' not in k and v[:,1].min()>.6 and v[:,1].max()<.95 and 'metatars' not in k and v[:,0].min()>.2])
def small(v): u,s,vt=np.linalg.svd(v-v.mean(0),full_matrices=False); return vt[2],vt[0]
ps,_=small(hb[hb[:,1]>78]); mh=MP[(W[:,7]>.9)]; pt,_=small(mh)
TW=[0.0]
S1=frame(sE,sW,np.array([0,0,1.])); T1=frame(tE,tW,mc('FfL')); a=S1.T@ps; b=T1.T@pt; tw=np.degrees(np.arctan2(b[0],b[2])-np.arctan2(a[0],a[2])); tw=(tw+90)%180-90; tw=tw-180 if tw>0 else tw; print('twist',tw,a.round(2),b.round(2)); TW[0]=tw
crotch=MP[(np.abs(MP[:,0])<.8)&(MP[:,1]>70)&(MP[:,1]<100)][:,1].min(); print('crotch MH',crotch)
YS=[60,83,sH[1],99,113,139.0,145.5,156,172]; YT=[crotch-23,crotch,97.5-3,104.5,118.5,141.5,146.5,156.5,176]
def seg(p,k,twist=0):
    a,b,f,A,Bb,Fv=fr[k]; S=frame(a,b,np.array(f,float)); T=frame(A,Bb,np.array(Fv,float)); q=(p-a)@S; L=np.linalg.norm(a-b); M=np.linalg.norm(A-Bb); t=-q[:,1]/L
    if twist:
        an=np.radians(twist*np.clip(0.12+0.88*t,0,1.0)); c,s=np.cos(an),np.sin(an); q=np.stack([q[:,0]*c+q[:,2]*s,q[:,1],-q[:,0]*s+q[:,2]*c],1)
    q[:,1]*=M/L; return A+q@T.T,t
ARM=re.compile('biceps brachii|triceps brachii|brachialis|brachioradialis|coracobr|anconeus|carpi|digitorum (superf|prof)|pollicis|palmaris|pronator|supinator|indicis|humerus|radius|ulna|retinaculum of left wrist|extensor digit(orum|i minimi)#|digiti minimi.*hand|forearm|carpal|hand')
def warp(v,name):
    p=v.copy(); x,y=p[:,0],p[:,1]; tr=np.stack([x*np.interp(y,[83,100,113,130,141],[1.1,1.05,1.0,1.06,1.1]),np.interp(y,YS,YT),p[:,2]],1)
    leg,_=seg(p,'th'); sh,_=seg(p,'sh'); wk=ss(3.5,-3.5,(p-sK)@n(sH-sK)); leg=leg*(1-wk[:,None])+sh*wk[:,None]; wl=ss(93.5,81.5,y)*(x>-.5)
    arm=bool(ARM.search(name)) and not re.search('foot|femor',name)
    if arm or re.search('eltoid|pectoralis major|latiss|teres|infrasp|supras|subscap|trapez|clavicle|scapula',name):
        ua,_=seg(p,'ua'); fa,_=seg(p,'fa',TW[0]); we=ss(3.0,-3.0,(p-sE)@n(sS-sE)); a=ua*(1-we[:,None])+fa*we[:,None]
        wa=np.ones(len(p)) if arm else ss(10.5,18.0,x)
        if arm and re.search('biceps|triceps|coraco',name): wa=ss(9.5,15.5,x)
        tr=tr*(1-wa[:,None])+a*wa[:,None]; wl=wl*(1-wa)
    return tr*(1-wl[:,None])+leg*wl[:,None]
SKIP=re.compile('orbicul|zygom|nasal|labii|anguli|risor|mentalis|buccin|frontalis|temporalis|masseter|papill|platysma|skin|hair|brow|lip#|diaphragm|crico|aryt|vocal|thyro|glos|hyoid|palat|uvul|rectus#.*eye|superioris#FJ13|raph|(?<!semi)membran|choroid|ligament|tarsal plate|trochlea|oblique#FJ13|conus|teeth|tooth|gingiva|incisor|molar|canine|papill|raphe|(superior|inferior|lateral|medial) (rectus|oblique)#',re.I)
def left():
    o={}
    for k,(v,f) in P.items():
        if SKIP.search(k): continue
        v=v*100
        if v[:,0].max()<1.5 and v[:,0].min()<-2: continue   # правая половина
        o[k]=(warp(v,k),f)
    return o
if __name__=='__main__':
    o=left(); pickle.dump(o,open('/home/claude/anat/left.pkl','wb')); print(len(o))
