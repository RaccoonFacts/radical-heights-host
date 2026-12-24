from two import *
for p in pids():
    s=Two(p); w,ac=world(s); host=s.q(w+0xf8)!=0
    pcs=[a for a in ac if a and s.cls(a)=='ShooterPlayerController']; pc=[a for a in pcs if (not host) or s.r(a+0x98,1)[0]==2][0]; pw=s.q(pc+0x3a0)
    print('HOST' if host else 'GUEST','inv n',s.i(pw+0xbd8),[hex(s.q(s.q(pw+0xbd0)+8*i)) for i in range(max(0,min(5,s.i(pw+0xbd8))))],'cur',hex(s.q(pw+0xc48)),'srvEq',hex(s.q(pw+0xb30)),'ps',hex(s.q(pw+0x3b8)),'ctrl',hex(s.q(pw+0x3d0)),'pcstate',s.nm(s.i(pc+0x3a8)))
    for a in ac:
        if a and s.cls(a)=='Weap_Fists_C' and (s.q(a+0xb20)==pw or s.q(a+0xa0) in(pw,pc)): print('   fists',hex(a),'owner',s.cls(s.q(a+0xa0)) if s.q(a+0xa0) else None,'mypawn',hex(s.q(a+0xb20)),'role',s.r(a+0x120,1)[0],'remote',s.r(a+0x98,1)[0],'state',s.i(a+0xb2c))
    gs=s.q(w+0x58)
    for o,n,t,pp in fields(s,s.q(pw+0x10)):
        if re.search('spawn|drop|glide|land|dive|parachute|fall|Freeze|Lock',n,re.I) and t in('BoolProperty','FloatProperty','ByteProperty','IntProperty'): print('     ',n,val(s,pw,t,pp),end=';')
    print()
