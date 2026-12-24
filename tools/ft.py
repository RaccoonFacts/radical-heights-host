from watch import *
s=Ctl(); bc,bp=snap(s)
print(collections.Counter((s.cls(s.q(p+0xc48)),s.i(p+0xbd8)) for p in bp).most_common(12))
n=0
for c in bc:
    p=s.q(c+0x3a0); m=s.q(s.q(s.q(c+0x4a8)+0x80)+0x80); w=s.q(p+0xc48)
    if s.cls(m)=='ShooterAIState_Melee' or 'Fire' in s.cls(s.q(s.q(p+0x1120)+0x100)):
        n+=1
        if n>5: continue
        l=loc(s,p); others=sorted((((loc(s,q)[0]-l[0])**2+(loc(s,q)[1]-l[1])**2)**.5/100) for q in s.index()['TASC_Enforcer_C'] if q!=p and s.q(q+0x178) and s.q(q+0x3d0))[:2]
        print(s.cls(m),s.cls(w),'nearest m',[round(x,1) for x in others],'body',s.cls(s.q(s.q(p+0x1120)+0x100)),'678',hex(s.q(c+0x678)),'action',s.cls(s.q(c+0x4b0)) if s.q(c+0x4b0) else None)
g=[s.q(p+0xc48) for p in bp if 'Fists' not in s.cls(s.q(p+0xc48))]
if g: dump(s,g[0],'Ammo|Clip|Mag|Damage|Pawn|Inst|State',('Actor','Object'))
