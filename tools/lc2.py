from h3 import *
f=H.q(H.q(hp)+0x678)-H.base; print('pawn678',hex(f)); c=H.q(hp+0x3d0); print('ctl',H.cls(c),'Player',[ (n,hex(H.i(q+0x50)),H.cls(H.q(c+H.i(q+0x50))) if H.q(c+H.i(q+0x50)) else None) for o,n,t,q in fields(H,H.q(c+0x10)) if n=='Player'])
for o in(0x700,0x708,0x710,0x718): print(hex(o),hex(H.q(H.q(c)+o)-H.base))
open('lc_f.txt','w').write('%x %x'%(f,H.q(H.q(c)+0x710)-H.base))
