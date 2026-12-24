from watch import *
from rdis import root,dis
s=Ctl(); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); m=s.q(ch+0x400); b=s.base
for c in('ShooterCharacterMovement','CharacterMovementComponent'):
    for o in s.index()[c]:
        if s.name(s.q(o+0x20)).startswith('Default__') or s.name(o).startswith('Default__'): print(s.path(o)[-80:],'JumpZ',s.f(o+0x1a8),'grav',s.f(o+0x1a0))
print('others jumpz',collections.Counter(round(s.f(o+0x1a8),2) for o in s.index()['ShooterCharacterMovement']))
print('hold time',s.f(ch+0x4a4)); time.sleep(1); print('hold time',s.f(ch+0x4a4),'flags',s.r(ch+0x4a0,1).hex())
vt=s.q(ch)-b; mvt=s.q(m)-b; print('vt',hex(vt),hex(mvt)); open('jvt.txt','w').write(' '.join(hex(s.q(b+vt+8*i)-b) for i in range(0x200))+'\n'+' '.join(hex(s.q(b+mvt+8*i)-b) for i in range(0x180)))
def fn(a,lim=0x300): r=root(a); print('\n==',hex(a),r and hex(r[0])); dis(r[0],r[1][1]) if r else dis(a,a+0x60)
for a in(0x18c2fe0,0x18c3010,0x22e8240,0x19270b0,0x561d70,0x562e50,0x550c00): fn(a)
ic=[o for o in s.index()['InputComponent']]; print('inputs',[s.path(o)[-90:] for o in ic][:8])
