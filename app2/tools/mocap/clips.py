from rt import *
C={}
def put(k,F,ms): check(k,F); C[k]=pack(F,ms)
# спокойная стойка живого человека
F=ground(retarget('82_08',.3,8.6,30)); e,m=best(F,150,len(F['r'])-32,28); print('idle',e,m); G=loop(crop(F,0,m+28),28); put('idle',rs(G,len(G['r'])//2),len(G['r'])/30*1000)
def walkc(k,f,a,b,lo,hi,n2,slow=1.):
    F=ground(retarget(f,a,b,60,sm=1.6,headpitch=-7),treadmill=True); b_=None
    for st in range(4,30,4):
        X=crop(F,st,len(F['r'])); e,m=best(X,lo,hi,8)
        if b_ is None or e<b_[0]: b_=(e,m,st)
    e,m,st=b_; G=loop(crop(F,st,st+m+8),8); print(k,'цикл с',m/60,'ошибка',round(e,3)); put(k,rs(G,n2),m/60*1000*slow)
walkc('walk','35_01',0,3,50,90,32); walkc('brisk','07_12',.15,2.15,45,85,32)
# приветствие солнцу
F=ground(retarget('144_32',4.4,21.9,30),hands=True); G=loop(F,20); put('sun',rs(G,len(G['r'])//3),len(G['r'])/30*1000)
# вдох, руки вверх
F=ground(retarget('144_32',.75,3.3,30,headpitch=-14)); G=loop(F,16); put('win',rs(G,len(G['r'])//2),len(G['r'])/30*1000*1.7)
json.dump(C,open('clips.json','w')); print({k:len(v['d']) for k,v in C.items()},sum(len(v['d']) for v in C.values()))
