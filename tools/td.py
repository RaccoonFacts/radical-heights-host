from watch import *
from rdis import *
s=Ctl(); c=s.one('TASC_Enforcer_C'); v=s.q(c); ac=s.cdo('Actor'); va=s.q(ac)
base=s.base
for i in range(0x200//8,0x900//8):
    a=s.q(va+8*i)-base; b=s.q(v+8*i)-base
    if a!=b and 0x260000<b<0x2e0000 and i<0x620//8: print(hex(8*i),hex(b))
