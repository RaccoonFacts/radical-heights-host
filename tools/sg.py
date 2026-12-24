from watch import *
s=Ctl(); bc,bp=snap(s); dt=[o for l in s.index().values() for o in l if s.name(o)=='DamageType' and 'Class' in s.cls(o)]
print([(s.path(x),s.cls(x)) for x in dt]); p=bp[0]; r=s.q(p+0x178); print('rot',[round(s.f(r+0x190+4*i),1) for i in range(3)],'quat',[round(s.f(r+0x150+4*i),2) for i in range(4)])
print([(s.cls(s.q(q+0xc48)),s.i(s.q(q+0xc48)+0xb2c)) for q in bp[:10]])
