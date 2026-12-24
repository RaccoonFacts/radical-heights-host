from two import *
s=Two(pids()[0]); w,ac=world(s); c=[a for a in ac if a and s.cls(a)=='TASC_Enforcer_C'][5]; v=s.q(c)
f=[(o,hex(s.q(v+o)-s.base)) for o in range(0,0xe00,8) if 0x2b0000<=s.q(v+o)-s.base<0x300000]; print(f)
