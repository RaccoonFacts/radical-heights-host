from h3 import *
hm=H.q(hp+0x400); f=H.q(H.q(hp)+0x678); print('IsLocallyControlled(guest pawn on host)',H.native(f,hp)&0xff,'260',H.r(hm+0x260,1).hex())
for o in(0x588,0x5a8,0x830,0x858,0x870): print(hex(o),hex(H.q(H.q(hm)+o)-H.base))
print('char 0x830/0x858', hex(H.q(H.q(hp)+0x830)-H.base),hex(H.q(H.q(hp)+0x858)-H.base))
print('remote',H.r(hp+0x98,1),'role',H.r(hp+0x120,1))
