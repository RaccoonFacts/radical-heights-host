from watch import *
s=Ctl(); bc,bp=snap(s)
rd=[o for l in s.index().values() for o in l if s.name(o)=='ShooterState_UpperBody_Ready' and 'Class' in s.cls(o)][0]
for p in bp:
    if s.cls(s.q(s.q(p+0x1120)+0x100))=='ShooterState_Spawn': s.native(s.base+0x2914c0,p,rd)
last={p:loc(s,p) for p in bp}
for i in range(6):
    time.sleep(5); now={p:loc(s,p) for p in bp}
    mv=[((now[p][0]-last[p][0])**2+(now[p][1]-last[p][1])**2)**.5/100 for p in bp]
    print('walked>1m',sum(m>1 for m in mv),'max',round(max(mv),1),dict(collections.Counter(s.cls(s.q(s.q(p+0x1120)+0x100)) for p in bp)),dict(collections.Counter(s.cls(s.q(s.q(c+0x4a8)+0x80)) for c in bc)),'moveaction',sum(s.q(c+0x4b0)!=0 for c in bc)); last=now
b=bc[0]; pf=s.q(b+0x448); dump(s,pf,'.',('Object','ActorComponent'))
for c in ('RecastNavMesh','NavigationSystem','NavMeshBoundsVolume','AbstractNavData'): print(c,[s.path(o) for o in s.index(True).get(c,[])][:6])
