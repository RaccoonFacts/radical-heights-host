from two import *
from gp import V
import math
s=Two(pids()[0])
def snap():
    w,a=world(s); gs=s.q(w+0x58); zs=s.q(gs+0x878); o=[]
    zc=lambda l:None
    for b in a:
        if b and s.cls(b)=='TASC_Enforcer_C' and s.q(b+0x3d0) and not s.r(b+0x1140,1)[0]&1:
            c=s.q(b+0x3d0); h=s.q(c+0x4a8); h=s.q(h+0x80) if h else 0; m=s.q(h+0x80) if h else 0
            o.append((b,s.cls(c)[:12],V(s,b),s.cls(m)[15:] if m else None,round(s.f(b+0x1144)),bool(s.q(c+0x4b0))))
    return o
if __name__=='__main__':
    A=snap(); time.sleep(8); D={x[0]:x for x in snap()}
    for b,c,l,m,hp,t in A:
        if b in D: print(c,l,'moved',round(math.dist(l,D[b][2])/100,1),'m',m,'->',D[b][3],'hp',hp,'->',D[b][4],'target',t)
