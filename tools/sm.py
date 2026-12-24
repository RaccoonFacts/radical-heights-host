from two import *
s=Two(pids()[0]); d=s.cdo('ShooterCharacterMovement'); v=s.q(d); vb=s.q(s.cdo('CharacterMovementComponent'))
for n in('ServerRequestCompressedMoves','ClientAckCompressedMove','ServerMove','ServerMoveDual','ClientAdjustPosition'):
    try:
        f=s.func(d,n); f=f[0] if isinstance(f,tuple) else f; print(n,hex(s.q(f+0xb0)-s.base),'flags',hex(s.i(f+0x88)&0xffffffff))
    except KeyError: print(n,'missing')
print([(hex(o),hex(s.q(v+o)-s.base),'' if s.q(v+o)==s.q(vb+o) else '*') for o in range(0x600,0xb80,8)])
