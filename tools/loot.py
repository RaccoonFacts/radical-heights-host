from watch import *
s=Ctl(); ix=s.index(True)
c=collections.Counter({k:len(v) for k,v in ix.items() if re.search('(?i)pickup|loot|spawner|crate|vending|ATM',k)}); print(c.most_common(50))
bc,bp=snap(s); b=bc[0]; st=s.q(s.q(b+0x4a8)+0x80); dump(s,st,'.',('Object',))
v=s.q(st); print('GetLoot vt',[(hex(8*i),hex(s.q(v+8*i)-s.base)) for i in range(0x1f8//8,0x268//8)])
fs=s.q(b+0x4a8); v=s.q(fs); print('FSM vt',[(hex(8*i),hex(s.q(v+8*i)-s.base)) for i in range(0x1f8//8,0x268//8)])
print('mem',s.r(b+0x4b8,0x1a0).hex())
nav=s.one('RecastNavMesh') if False else [o for o in ix['RecastNavMesh'] if 'Default__' not in s.name(o)][0]
dump(s,nav,'.',('Actor','Object'))
