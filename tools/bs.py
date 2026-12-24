from watch import *
s=Ctl(); bc,bp=snap(s); p=bp[0]; b=s.q(p+0x3d0)
st=s.q(s.q(p+0x1120)+0x100); dump(s,st,'.',('Object',)); print('5a',s.r(st+0x58,4).hex())
dump(s,p,'^(CurrentWeapon|ServerEquippedWeapon|Inventory|InventoryWeaponPackages|bIsDying|Mesh|DesiredWeaponIndex)$',('Object',)); print('1430',s.r(p+0x1430,2).hex(),'1462',s.r(p+0x1462,1).hex(),'e62',s.r(p+0xe62,1).hex())
for o in bc[:1]:
    dump(s,o,'.',('Actor','Object')); h=s.q(o+0x4a8); print('HFSM',s.cls(h)); dump(s,h,'.',('Object',)); print(s.r(h+0x28,0x100).hex())
    v=s.q(h); print([hex(s.q(v+8*i)-s.base) for i in range(0x1f8//8,0x2c0//8)])
print('IgnoreMove', s.r(b+0x3d0,16).hex())
c=s.q(b+0x10); print(s.supers(c)); v=s.q(b); print([ (hex(8*i),hex(s.q(v+8*i)-s.base)) for i in range(0x200//8,0x7a0//8) if 0x200000<s.q(v+8*i)-s.base<0x240000])
