from watch import *
s=Ctl()
for l in list(s.index().values()):
    for o in l:
        if s.name(o) in('ZoneCloseTimes','MapZones','EZoneStatus','ZoneCloseData','MapZone','SafeZoneThresholdForFinalShowdown') : print(s.path(o),s.cls(o),hex(s.i(o+0x50)))
        if s.name(o) in('ZoneCloseData','MapZone') and s.cls(o)=='ScriptStruct':
            for own,nm,t,q in fields(s,o): print('    ',nm,t,hex(s.i(q+0x50)))
gm=s.one('GameMode_LMS_C'); dump(s,gm,'.',('Actor','Object','Info'))
gs=s.one('GameState_LMS_C'); a=s.q(gs+0x878); print('zone0',s.r(a,0x60).hex()); print('zone1',s.r(a+0xa0,0xa0).hex())
print('stride a0:'); n=s.i(gs+0x880)
for i in range(0,n,9): z=a+0xa0*i; print(i,'st',s.r(z+8,1)[0],'I,J',s.i(z+0x94),s.i(z+0x98),'pts',s.i(z+0x18),[round(s.f(s.q(z+0x10)+4*k)) for k in range(6)] if s.i(z+0x18)>1 else '','poi',s.i(z+0x28))
