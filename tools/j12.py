from watch import *
s=Ctl(); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); b=s.base
ic=s.q(ch+0x128); p=s.q(ic+0x168)
print('ch',hex(ch),'idx',hex(s.i(ch+0xc)))
for i in(24,25,26,35,36):
    d=s.q(p+i*0xb0+0x40); r=s.r(d,0x40); print(i,[hex(x-b) if b<x<b+0x4b00000 else hex(x) for x in struct.unpack('<8Q',r)])
