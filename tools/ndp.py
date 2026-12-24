from watch import *
s=Ctl()
for c in('NetDriver','IpNetDriver','NetConnection','World','ActorChannel'):
    d=s.cdo(c); print('==',c,[(nm,hex(s.i(q+0x50))) for o,nm,t,q in fields(s,s.q(d+0x10)) if o in(c,)])
d=s.cdo('IpNetDriver'); print('cfg',s.get(d,'NetConnectionClassName'),s.get(d,'NetServerMaxTickRate'),s.get(d,'MaxClientRate'))
print('IpNetDriver class',[hex(o) for l in s.index().values() for o in l if s.name(o)=='IpNetDriver' and s.cls(o)=='Class'])
