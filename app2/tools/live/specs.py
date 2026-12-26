SPEC={
 'pushup':dict(src=('pushup',18.0,20.0),speed=.6,sym=1,con='WL! WR! ToeL! ToeR!',loop='cyc'),
 'childs_pose':dict(src=('childs_pose',6.8,10.5),sym=1,con='KL! KR! ToeL! ToeR!',keep='sh ft',phm=(0,12),P0at=((0,40,-28),(0,27.5,-38.5)),loop='pp',hold=(.6,3.0)),
 'curl_up':dict(src=('curl_up',5.2,8.4),sym=1,con='ToeL! ToeR! HeelL! HeelR!',keep='th sh ft ua fa ha',fixP0=(1,1,1),loop='pp',hold=(.5,1.2)),
 'bird_dog':dict(smooth=3.,src=('bird_dog',22.8,25.4),con='WL WR KL KR ToeL ToeR',loop='pp',speed=.8,hold=(.5,1.6),both=1),
 'down_dog':dict(src=('down_dog',5.2,10.5),sym=1,con='WL! WR! ToeL! ToeR!',loop='pp',hold=(.5,3.)),
}
SPEC['side_plank']=dict(src=('side_plank',14.0,19.2),con='EL! WL! ToeL! ToeR!',wj=dict(ER=0,WR=0),keep='uaR faR haR',loop='cyc')
SPEC['glute_bridge']=dict(src=('bridge_dn',26.0,28.2),P0y=(11,31),sym=1,con='ToeL! ToeR! HeelL! HeelR! TL! TR!',loop='pp',hold=(1.2,.5))
SPEC['toe_tap']=dict(src=('toe_tap',16.6,19.6),con='',fixP0=(1,1,1),keep='uaL uaR faL faR haL haR',loop='pp',hold=(.4,.5),both=1)
#SPEC['supine_twist']=dict(src=('supine_twist',7.2,12.5),con='',loop='pp',hold=(.6,2.6))
SPEC['pil_swan']=dict(src=('swan',5.8,9.4),sym=1,con='WL! WR! ToeL! ToeR!',loop='pp',hold=(.6,1.2))
SPEC['sphinx']=dict(src=('sphinx',37.4,40.4),sym=1,con='EL! ER! WL! WR! ToeL! ToeR!',loop='pp',hold=(.6,2.4))
#SPEC['hip_flexor_stretch']=dict(src=('hip_flexor',9.0,13.5),con='KR! AL! AR! ToeL! ToeR!',keep='uaR faR haR uaL faL haL',loop='pp',hold=(.6,2.4))
#SPEC['lizard']=dict(src=('lizard',8.5,13.0),con='AL! AR!',loop='pp',hold=(.6,2.4))
SPEC['wall_sit']=dict(src=('wall_sit',6.5,11.5),af=(.8,1),pin=dict(P0=(0,0,1),C7=(0,0,1)),sym=1,con='ToeL! ToeR! HeelL! HeelR!',loop='pp',hold=(.6,2.4))
SPEC['pendulum']=dict(src=('pendulum',7.2,11.2),con='WL! ToeL! ToeR! HeelL! HeelR!',loop='cyc')
SPEC['pil_leg_circles']=dict(src=('leg_circles',586.4,592.0),con='',fixP0=(1,1,1),loop='cyc')
SPEC['row']=dict(src=('row',36.4,42.6),sym=1,arms=.35,armrx=-34,con='ToeL! ToeR! HeelL! HeelR!',loop='cyc')
SPEC['pullup']=dict(src=('pullup',37.0,42.6),sym=1,con='WL! WR!',loop='cyc')
SPEC['pil_roll_up']=dict(src=('roll_up',701.2,708.6),sym=1,con='HeelL! HeelR!',fixP0=(1,1,1),loop='cyc')
SPEC['overhead_press']=dict(src=('ohp',35.4,43.6),sym=1,arms=.5,con='ToeL! ToeR! HeelL! HeelR!',loop='cyc')
SPEC['plank']=dict(src=('fplank',1236.6,1242.6),sym=1,con='EL! ER! WL! WR! ToeL! ToeR!',loop='pp',hold=(1.2,1.2))
SPEC['sl_rdl']=dict(src=('sl_rdl',28.2,32.4),con='ToeL! HeelL!',loop='pp',hold=(.5,.4))
#SPEC['one_arm_row']=dict(src=('one_arm_row',13.2,19.8),con='WL! ToeL! ToeR! HeelL! HeelR!',wj=dict(EL=.3,WL=.3),loop='cyc')
#SPEC['bicycle']=dict(src=('bicycle',609.2,615.6),con='',fixP0=(1,1,1),loop='cyc')
#SPEC['pil_side_kicks']=dict(src=('side_kicks',637.4,641.6),con='',fixP0=(1,1,1),loop='cyc')
SPEC['pil_leg_pull_front']=dict(src=('leg_pull',1289.8,1291.4),con='WL! WR! ToeL ToeR',keep='ua fa ha',pin=dict(P0=(0,1,0),C7=(0,1,0)),loop='pp',hold=(.5,.9),speed=.75,both=1)
SPEC['pallof']=dict(src=('pallof',15.3,22.2),arms=.5,con='ToeL! ToeR! HeelL! HeelR!',loop='cyc')
SPEC['rev_crunch']=dict(src=('rev_crunch',1098.2,1100.4),sym=1,con='TL! TR!',P0y=(11,27),P0r='HC',loop='pp',hold=(.3,.4))
#SPEC['squat_hold']=dict(src=('squat_deep',40.4,42.2),sym=1,con='ToeL! ToeR! HeelL! HeelR!',loop='pp',hold=(.6,3.0))
SPEC['leg_swings']=dict(speed=.85,src=('leg_swings',17.0,19.0),con='ToeR! HeelR!',keep='ua fa ha',wj=dict(EL=0,ER=0,WL=0,WR=0),loop='cyc')
SPEC['cossack']=dict(src=('cossack',18.4,28.4),armsref=1,P0y=(53,80),P0w=(0,1,0),con='AL! AR!',loop='cyc')
SPEC['pil_spine_stretch']=dict(src=('spine_stretch',6.8,10.6),sym=1,con='HeelL! HeelR!',fixP0=(1,1,1),loop='pp',hold=(.6,1.6))
