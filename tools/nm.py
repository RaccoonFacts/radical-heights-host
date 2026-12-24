from two import *
s=Two(pids()[0]); w,ac=world(s); print('isclient byte',s.r(s.base+0x3b723cb,1),s.r(s.base+0x3b723c0,16).hex()); d=s.q(w+0x38)
print('netmode',s.native(s.base+0x14e16a0,d)&0xff if d else None)
