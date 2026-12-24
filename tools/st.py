from watch import *
import rdis
s=Ctl()
def one(c): return s.cdo(c)
sp=one('ShooterState_Spawn'); sup=s.q(s.q(sp+0x10)+0x30); print('super',s.name(sup)); base=[o for o in s.index()[s.name(sup)] if s.name(o).startswith('Default__')][0]
v1,v2=s.q(sp),s.q(base)
for i in range(60,130):
    a,b=s.q(v1+8*i)-s.base,s.q(v2+8*i)-s.base
    if not 0x1000<a<0x4021000: break
    print(hex(i*8),hex(a),'' if a==b else 'OVERRIDE of '+hex(b))
o=[x for x in s.index()['ShooterState_Spawn'] if s.name(x).endswith('_1') or s.name(x)=='ShooterState_Spawn_1'][:1]
pc=s.one('ShooterPlayerController'); sm=s.q(s.q(pc+0x3a0)+0x1120); dump(s,s.q(sm+0x100),'.',('Object',))
print('raw',s.r(s.q(sm+0x100)+0x28,0x60).hex())
