from two import *
s=Two(pids()[0]); w,ac=world(s); gm=s.q(w+0xf8)
b=[a for a in ac if a and s.cls(a)=='BP_PlayerSimController_C'][0]; pc=[a for a in ac if a and s.cls(a)=='ShooterPlayerController'][0]
for n,a in(('bot',b),('pc',pc),('gm',gm)): print(n,'netmode',s.native(s.base+0x11d3140,a)&0xff)
print('ps class',hex(s.q(gm+0x430)))
s.native(s.base+0x136eea0,b); ps=s.q(b+0x3b8); print('bot ps now',hex(ps), s.cls(ps) if ps else None)
v=s.q(b); print('bot vt',[hex(8*i) for i in range(0,0x900//8) if s.q(v+8*i)-s.base in(0x136eea0,0x219d40)])
print('pc pawncls', hex(s.native(s.base+0x241880,gm,pc)))
s.native(s.base+0x252ec0,gm,pc); print('pc pawn',hex(s.q(pc+0x3a0)))
s.native(s.base+0x252ec0,gm,b); print('bot pawn',hex(s.q(b+0x3a0)))
