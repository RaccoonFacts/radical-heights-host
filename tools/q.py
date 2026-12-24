from two import *
s=Two(pids()[0]); w,ac=world(s); gm=s.q(w+0xf8); o=s.q(gm+0x540); print('0x540',hex(o),s.cls(o) if o else None)
if o: f=s.q(s.q(o)+0x600); print(hex(f-s.base),'->',s.native(f,o)&0xff)
c=[a for a in ac if a and s.cls(a)=='TASC_Enforcer_C'][5]
f=s.q(s.q(c)+0x658); print('should',hex(f-s.base)); print('role',s.r(c+0x120,1),'flags',s.r(c+0x150,4).hex())
print([(n,hex(s.i(p+0x50))) for o_,n,t,p in fields(s,s.q(gm+0x10)) if 0x538<=s.i(p+0x50)<=0x548])
