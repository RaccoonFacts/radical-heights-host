from give import *
s=Ctl(); bc,bp=snap(s); gd=s.one('ShooterGameData')
z=sorted(round(loc(s,p)[2]) for p in bp); print('bot heights min/med/max',z[0],z[len(z)//2],z[-1])
fists=s.q(gd+0x5b8); pistol=s.q(gd+0x5b0); n=0
for i,p in enumerate(bp):
    if s.i(p+0xbd8)==0:
        give(s,p,fists); n+=1
print('gave gear to',n)
b=bc[0]; dump(s,b,'.',('Actor','Object'))
h=s.q(b+0x4a8); print('brain',s.cls(h)); dump(s,h,'.',('Object',))
last={p:loc(s,p) for p in bp}
for i in range(5):
    time.sleep(5); now={p:loc(s,p) for p in bp}
    mv=[((now[p][0]-last[p][0])**2+(now[p][1]-last[p][1])**2)**.5/100 for p in bp]
    st=collections.Counter(s.cls(s.q(s.q(p+0x1120)+0x100)) for p in bp)
    print('moving sideways >1m:',sum(m>1 for m in mv),'max m',round(max(mv)),'heights',round(min(v[2] for v in now.values())),round(max(v[2] for v in now.values())),dict(st)); last=now
snap(s)
