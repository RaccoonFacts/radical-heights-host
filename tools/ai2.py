from two import *
s=Two(pids()[0]); s.index(True); I=s.index()
c=[x for x in I['BP_PlayerSimController_C'] if s.q(x+0x3a0)][0]; h=s.q(c+0x4a8); print('h',s.cls(h),s.name(h)); 
for o in range(0x28,0x140,8):
    q=s.q(h+o)
    if 0x10000<q<0x7fff00000000:
        try: 
            n=s.cls(q)
            if n: print(hex(o),n,s.name(q))
        except Exception: pass
m=s.q(h+0x80); print('m',s.cls(m)); v=s.q(m); print([(hex(x),hex(s.q(v+x)-s.base)) for x in range(0x1f0,0x280,8)])
v=s.q(h); print('h vt',[(hex(x),hex(s.q(v+x)-s.base)) for x in range(0x1f0,0x420,8)])
