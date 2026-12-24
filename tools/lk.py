from watch import *
s=Ctl(); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); base=s.base
for n in('SetLockPrimaryFire','SetLockMovement','SetLockSpawnAnimation','SetWantsToFire','WantsToFire','ServerSetPrimaryFireInput','IsJumpActive','OnFancyJump'):
    f=s.func(ch,n); print(n,hex(s.q(f+0xb0)-base))
print('1430',s.r(ch+0x1430,16).hex(),'1510',s.r(ch+0x1510,16).hex(),'wants',s.call(ch,'WantsToFire'))
