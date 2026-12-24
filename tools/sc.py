from watch import *
s=Ctl(); gs=s.one('GameState_LMS_C')
for own,nm,t,q in fields(s,s.q(gs+0x10)):
    if t=='StructProperty' and s.name(s.q(q+0x78))=='LMSConfig':
        b=gs+s.i(q+0x50); print('LMSConfig at',nm,hex(s.i(q+0x50)))
        for o2,n2,t2,q2 in fields(s,s.q(q+0x78)):
            of=s.i(q2+0x50); print('  ',n2,t2,hex(of),s.f(b+of) if t2=='FloatProperty' else s.i(b+of) if t2=='IntProperty' else '')
            if n2=='ZoneCloseTimes':
                p,n=s.q(b+of),s.i(b+of+8)
                print([(round(s.f(p+12*i),2),s.i(p+12*i+4),s.r(p+12*i+8,1)[0]) for i in range(n)])
en=[o for l in s.index().values() for o in l if s.name(o)=='EZoneStatus'][0]; p,n=s.q(en+0x40),s.i(en+0x48); print([s.fname(s.i(p+16*i)) if hasattr(s,'fname') else s.i(p+16*i) for i in range(n)] )
