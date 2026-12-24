from two import *
s=[Two(p) for p in pids()]; s=[t for t in s if t.q(world(t)[0]+0x38)][0]
w,_=world(s); gm=s.q(w+0xf8); v=s.q(gm)
print('vt',[(hex(8*i),hex(s.q(v+8*i)-s.base)) for i in range(0x748//8,0xa40//8)])
