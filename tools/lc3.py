from h3 import *
c=H.q(hp+0x3d0); own=H.q(H.q(H.q(H.base+0x3dac1f8)+0x30)+0xa0)
f=H.q(H.q(c)+0x678)-H.base; print(hex(f))
print('remote pc fields',[(n,hex(H.i(q+0x50)),val(H,c,t,q)) for o,n,t,q in fields(H,H.q(c+0x10)) if 'ocal' in n and t.endswith('Property')])
hpc=[a for a in ha if a and H.cls(a)=='ShooterPlayerController']
for a in hpc: print(hex(a),'local?',H.native(H.q(H.q(a)+0x678),a)&0xff,'remote',H.r(a+0x98,1),'pawn local?',H.native(H.base+0x1586560,H.q(a+0x3a0))&0xff)
open('lc_f.txt','w').write('%x'%f)
