from watch import *
from rdis import root,dis
s=Ctl(); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); b=s.base
vt=s.q(ch)-b
def fn(a): r=root(a); print('\n==',hex(a),r and hex(r[0])); dis(r[0],r[1][1]) if r else dis(a,a+0x40)
for n,o in(('Jump',0x750),('StopJumping',0x758),('CanJumpInternal',0x760),('SetJumpKeyDown_Impl',0xa70),('ToggleJumpStart_Impl',0xb90)): t=s.q(b+vt+o)-b; print('#####',n); fn(t)
for n in 'CanJump',: fn(0x12bf060)
print(s.fields if hasattr(s,'fields') else '')
for ic in s.index()['InputComponent']:
    if 'Enforcer_C_1' in s.path(ic) or 'PlayerController_0' in s.path(ic):
        print(s.path(ic)); 
        for q in range(0xe0,0x240,8):
            p,n=s.q(ic+q),s.i(ic+q+8)
            if 0<n<200 and p>0x10000: 
                L=[s.nm(s.i(p+k*8)) if False else None for k in range(1)]
                r=s.r(p,64); print(hex(q),n,r.hex()[:128])
