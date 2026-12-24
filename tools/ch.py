from watch import *
s=Ctl()
for c in('ActorChannel','IpConnection','NetConnection','DemoNetDriver','DemoNetConnection'):
    d=s.cdo(c); v=s.q(d); print(c,[(hex(8*i),hex(s.q(v+8*i)-s.base)) for i in range(0x1f8//8,0x2f0//8)])
