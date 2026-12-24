from give import *
s=Ctl(); s.inject(sys.argv[1]); print('patch',s.r(s.base+0x2e5e53,5).hex())
pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0)
for i in range(6): time.sleep(2); print([round(x) for x in loc(s,ch)])
snap(s)
