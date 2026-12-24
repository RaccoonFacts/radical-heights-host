from two import *
s=[Two(p) for p in pids()][0]; d=s.cdo('ShooterCharacter')
print([hex(x) for x in struct.unpack('<8Q',s.r(next(p for o,n,t,p in fields(s,s.q(d+0x10)) if n=='Health')+0x28,64))])
def net(c):
    d=s.cdo(c); out=[]
    for o,n,t,p in fields(s,s.q(d+0x10)):
        if not t.endswith('Property'): continue
        fl=s.q(p+0x38)
        if fl&0x20: out.append((o,n,t.replace('Property',''),hex(s.i(p+0x50)),hex(fl)))
    return out
for c in sys.argv[1:]:
    print('==',c); [print('  ',*x) for x in net(c) if x[0] not in('Actor',)]
