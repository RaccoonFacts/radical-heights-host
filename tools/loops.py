from props import *
from rdis import root,d,off,md
import functools
g=G()
@functools.lru_cache(None)
def calls(b):
    r=root(b); 
    if not r: 
        i=next(md.disasm(d[off(b):off(b)+8],b),None)
        return ((int(i.op_str,16),),(),()) if i and i.mnemonic=='jmp' and i.op_str.startswith('0x') else ((),(),())
    dc=[];vc=[];gl=[]
    from rdis import F
    a=r[0]; 
    for s_,e_ in blocks(a):
        for i in md.disasm(d[off(s_):off(e_)],s_):
            if i.mnemonic in('call','jmp'):
                if i.op_str.startswith('0x'):
                    t=int(i.op_str,16)
                    if i.mnemonic=='call' or not any(x<=t<y for x,y in blocks(a)): dc.append(t)
                else:
                    m=re.match(r'qword ptr \[r\w+ \+ (0x[0-9a-f]+)\]',i.op_str)
                    if m: vc.append(int(m[1],16))
            m=re.search(r'\[rip ([+-]) (0x[0-9a-f]+)\]',i.op_str)
            if m and i.mnemonic=='mov': gl.append(i.address+i.size+(1 if m[1]=='+' else -1)*int(m[2],16))
    return tuple(dc),tuple(vc),tuple(gl)
import rdis
starts=sorted((b,e) for b,e,u in rdis.F)
import bisect
S=[b for b,e in starts]
@functools.lru_cache(None)
def blocks(a):
    out=[]; i=bisect.bisect_left(S,a)
    while i<len(starts) and root(starts[i][0]) and root(starts[i][0])[0]==a: out.append(starts[i]); i+=1
    return out
@functools.lru_cache(None)
def wrap(b):
    dc,vc,gl=calls(b)
    if 0x88b3a0 in dc and 0x1c8 in vc and len(dc)<=4:
        for x in gl:
            n=g.nm(g.i(g.base+x)) if 0<=g.i(g.base+x)<2000000 else ''
            if re.match(r'^[A-Z]\w+$',n): return n
cdo={}
for o in g.objs():
    if g.name(o).startswith('Default__'): cdo[g.q(o+0x10)]=o
res=[]; tot=0
for c,o in cdo.items():
    if not re.match('/Script/ShooterGame|/Script/Engine',g.path(c)): continue
    vt=g.q(o); p=g.q(c+0x38)
    while p:
        if g.cls(p)=='Function':
            fl=g.i(p+0x88)&0xffffffff
            if fl&0x40 and fl&0x200000 or fl&0x40 and g.name(p).startswith('Server'):
                ex=g.q(p+0xb0)-g.base; n=g.name(p); tot+=1
                try:
                    dc,vc,_=calls(ex); start=[x for x in dc if x>0x1000 and x<0x700000]+[g.q(vt+x)-g.base for x in vc if x>0x150]
                    seen={ex:None}; q=[(x,ex,1) for x in start]; hit=None
                    while q and not hit:
                        x,pa,dep=q.pop(0)
                        if x in seen or not(0x1000<x<0x4021000): continue
                        seen[x]=pa
                        if wrap(x)==n: hit=x;break
                        if dep<4:
                            a,b,_=calls(x); q+=[(y,x,dep+1) for y in a]
                    if hit:
                        ch=[]; 
                        while hit: ch.append(hex(hit)); hit=seen[hit]
                        res.append((g.name(c),n,ch[::-1]))
                except Exception as e: print('err',n,e)
        p=g.q(p+0x28)
print('server functions checked',tot)
for r in res: print(*r)
