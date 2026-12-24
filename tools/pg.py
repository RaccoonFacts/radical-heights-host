from watch import *
import random
s=Ctl(); bc,bp=snap(s); ix=s.index()
L=[(o,loc(s,o)) for c in('LootBoxPickup_C','BP_weapon_vending_machine_C','BP_gear_vendingmachine_C','LootBoxPickup_Ammo_C') for o in ix[c] if 'Default__' not in s.name(o) and s.q(o+0x178)]
print('loot spots',len(L))
for b in bc:
    p=s.q(b+0x3a0); l=loc(s,p); near=sorted(L,key=lambda t:(t[1][0]-l[0])**2+(t[1][1]-l[1])**2)[:5]; s.native(s.base+0x225e80,b,random.choice(near)[0])
last={p:loc(s,p) for p in bp}
for i in range(9):
    time.sleep(4); now={p:loc(s,p) for p in bp}
    mv=[((now[p][0]-last[p][0])**2+(now[p][1]-last[p][1])**2)**.5/100 for p in bp]
    print('walked>1m',sum(m>1 for m in mv),'max',round(max(mv),1),dict(collections.Counter(s.cls(s.q(s.q(s.q(c+0x4a8)+0x80)+0x80)) for c in bc)),'action',sum(s.q(c+0x4b0)!=0 for c in bc),'min hp',min(s.f(p+0x1144) for p in bp)); last=now
gs=s.cdo('GameplayStatics'); dt=[o for l in ix.values() for o in l if s.name(o)=='DamageType' and 'Class' in s.cls(o)][0]
v=bp[-1]; c=s.q(v+0x3d0); pc=s.one('ShooterPlayerController')
for amt in(30.0,500.0):
    print('hp before',s.f(v+0x1144)); print('ret',s.call(gs,'ApplyDamage',v,amt,pc,s.q(pc+0x3a0),dt)); time.sleep(3); print('hp after',s.f(v+0x1144),'dying',s.get(v,'bIsDying'),'down',s.r(v+0x18f8,1).hex(),'ctl pawn',hex(s.q(c+0x3a0)))
snap(s)
