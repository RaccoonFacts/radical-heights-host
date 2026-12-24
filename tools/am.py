from watch import *
s=Ctl(); bc,bp=snap(s)
p=[p for p in bp if 'Fists' not in s.cls(s.q(p+0xc48))][0]; w=s.q(p+0xc48); print(s.cls(w))
dump(s,p,'(?i)ammo',('Actor','Object'))
t,pr=s.prop(w,'InstantConfig'); 
def st(o,base,strct,pre='',d=0):
    for own,nm,t,q in fields(s,strct):
        off=base+s.i(q+0x50)
        if t=='StructProperty' and d<2: st(o,off,s.q(q+0x78),pre+nm+'.',d+1)
        elif re.search('(?i)ammo|clip|mag|damage|range|speed|reload|time',nm):
            print('  ',pre+nm,t,hex(off),val(s,o+0,t,q) if base==0 else (s.f(o+off) if t=='FloatProperty' else s.i(o+off)))
for n in('InstantConfig','WeaponConfig','ProjectileConfig','FireModes','BaseConfig'):
    try: t,q=s.prop(w,n); print(n,t,hex(s.i(q+0x50)));  st(w,s.i(q+0x50),s.q(q+0x78),n+'.') if t=='StructProperty' else None
    except KeyError: pass
for own,nm,t,q in fields(s,s.q(w+0x10)):
    if own=='ShooterWeapon' and t in('StructProperty','ArrayProperty'): print(nm,t,hex(s.i(q+0x50)),s.name(s.q(q+0x78)))
