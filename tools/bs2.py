from watch import *
s=Ctl(); bc,bp=snap(s); p=bp[0]; sm=s.q(p+0x1120); st=s.q(sm+0x100)
cl=[o for l in s.index().values() for o in l if s.name(o)=='ShooterState_UpperBody_Ready' and 'Class' in s.cls(o)]; print('class',[hex(x) for x in cl],s.r(st+0x58,4).hex(),s.r(p+0x1430,2).hex())
s.native(s.base+0x2914c0,p,cl[0]); time.sleep(.5)
print('after',s.cls(s.q(sm+0x100)),'next',s.get(sm,'NextState'),s.r(p+0x1430,2).hex())
s.native(s.q(s.q(st)+0x208),st); print('OnExit alone',s.r(st+0x58,4).hex(),s.r(p+0x1430,2).hex())
s.native(s.base+0x2914c0,p,cl[0]); time.sleep(.5); print('after2',s.cls(s.q(sm+0x100)),'next',s.get(sm,'NextState'))
a=s.r(sm,0x190); time.sleep(1); b=s.r(sm,0x190); print('ticking',[hex(i) for i in range(0,0x190,4) if a[i:i+4]!=b[i:i+4]])
