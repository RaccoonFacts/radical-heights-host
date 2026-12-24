from two import *
for p in pids():
    s=Two(p); w,ac=world(s); host=s.q(w+0xf8)!=0
    cs=[a for a in ac if a and s.cls(a)=='TASC_Enforcer_C']
    print('HOST' if host else 'GUEST')
    for c in cs[:12]: print('  ',s.cls(s.q(c+0x3d0)) if s.q(c+0x3d0) else '-','role',s.r(c+0x120,1)[0],'inv',s.i(c+0xbd8),'cur',s.cls(s.q(c+0xc48)) if s.q(c+0xc48) else None,'srv',s.cls(s.q(c+0xb30)) if s.q(c+0xb30) else None,'hp',s.f(c+0x1144),'ps',hex(s.q(c+0x3b8)))
