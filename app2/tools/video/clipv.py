from vr import *
C={};G=[]
FL=lambda y,p=0:yawR(y,p)
# присед с гирей
L,f=lm('517533',27.45,30.75,sym=True); F=hinge(bones(L,f,pel=.8)); height(F); tg=feet(F,{'L':[(0,1,(17,9.5,0),FL(18))],'R':[(0,1,(-17,9.5,0),FL(-18))]},{'L':1,'R':1}); stretch(F,tg,'LR'); hands2(F,x=7,straight=False,lock=[0,-9,21]); G.append(done('squat',F,C=C))
# румынская тяга
L,f=lm('517541',28.3,33.1,sym=True); F=hinge(bones(L,f,pel=1)); lean(F,1.3); height(F); tg=feet(F,{'L':[(0,1,(11,9.5,0),FL(6))],'R':[(0,1,(-11,9.5,0),FL(-6))]},{'L':1,'R':1}); stretch(F,tg,'LR'); hands2(F,x=6); G.append(done('rdl',F,C=C))
# становая с гирей от пола
L,f=lm('517541',8.35,13.3,sym=True); F=hinge(bones(L,f,pel=.95)); height(F); tg=feet(F,{'L':[(0,1,(20,9.5,0),FL(22))],'R':[(0,1,(-20,9.5,0),FL(-22))]},{'L':1,'R':1}); knees(F,24); stretch(F,tg,'LR'); hands2(F,x=5); G.append(done('dead',F,C=C))
# махи гирей
L,f=lm('548744',18.95,20.95,sym=True,sm=1.8); F=hinge(bones(L,f,pel=.95)); height(F); tg=feet(F,{'L':[(0,1,(22,9.5,0),FL(24))],'R':[(0,1,(-22,9.5,0),FL(-24))]},{'L':1,'R':1}); knees(F,28); stretch(F,tg,'LR'); hands2(F,x=5); G.append(done('swing',F,k=7,C=C))
# болгарский присед
L,f=lm('517530',27.9,31.5); F=hinge(bones(L,f,pel=.7)); height(F); tg=feet(F,{'L':[(0,1,(9,9.5,22),FL(3))],'R':[(0,1,(-10,54,-60),FL(0,150))]},{'L':1}); stretch(F,tg,'L',.975); hang(F,out=13); G.append(done('bss',F,C=C))
# выпад назад
L,f=lm('551833',17.5,20.75); F=hinge(bones(L,f,pel=.6)); height(F)
tg=feet(F,{'L':[(0,1,(10,9.5,0),FL(2))],'R':[(0,.12,(-10,9.5,0),FL(-4)),(.46,.66,(-10,20.2,np.nan),FL(-3,50)),(.93,1,(-10,9.5,0),FL(-4))]},{'L':1}); stretch(F,tg,'L'); hang(F,out=14); o=fk(F); print('заднее колено от пола',o['KR'][:,1].min()); G.append(done('lunge',F,C=C))
json.dump(C,open('clipv.json','w')); M=json.load(open('/home/claude/mc/clips.json')); M.update(C); json.dump(M,open('/home/claude/mc/clips.json','w')); print({k:(v['ms'],v['n']) for k,v in C.items()}); stick('v3',G)
