import numpy as np
def rot(ax,d):
    d=np.radians(d); c,s=np.cos(d),np.sin(d); o=np.zeros_like(c); i=np.ones_like(c)
    M={'X':[[i,o,o],[o,c,-s],[o,s,c]],'Y':[[c,o,s],[o,i,o],[-s,o,c]],'Z':[[c,-s,o],[s,c,o],[o,o,i]]}[ax]
    return np.moveaxis(np.array(M),-1,0)
def load(p,step=4):
    L=open(p,errors='ignore').read().split('\n'); J=[]; st=[]; i=0; ch=0
    while 'MOTION' not in L[i]:
        w=L[i].split()
        if w and w[0] in('ROOT','JOINT'): J.append(dict(n=w[1],p=st[-1] if st else -1,off=None,ch=None,c0=0)); st.append(len(J)-1)
        elif w and w[0]=='End': st.append(-9)
        elif w and w[0]=='OFFSET' and st[-1]!=-9: J[st[-1]]['off']=np.array([float(v) for v in w[1:4]])
        elif w and w[0]=='CHANNELS': J[st[-1]]['ch']=w[2:]; J[st[-1]]['c0']=ch; ch+=int(w[1])
        elif w and w[0]=='}' : st.pop()
        i+=1
    X=np.array([[float(v) for v in l.split()] for l in L[i+3:] if l.strip()])
    X=X[1:]  # кадр 0 — поза «Т»
    X=X[::step]; R={}; P={}
    for k,j in enumerate(J):
        m=np.tile(np.eye(3),(len(X),1,1)); pos=np.tile(j['off'],(len(X),1))
        for a,c in enumerate(j['ch']):
            v=X[:,j['c0']+a]
            if 'position' in c: pos=pos.copy(); pos['XYZ'.index(c[0])if 0 else slice(None),'XYZ'.index(c[0])]=v+j['off']['XYZ'.index(c[0])]
            else: m=m@rot(c[0],v)
        if j['p']<0: R[j['n']]=m; P[j['n']]=pos
        else: pn=J[j['p']]['n']; R[j['n']]=R[pn]@m; P[j['n']]=P[pn]+np.einsum('nij,j->ni',R[pn],j['off'])
    return J,R,P,30*4/step
