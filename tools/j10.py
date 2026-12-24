from watch import *
s=Ctl(); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); b=s.base
k_=s.native(b+0x40fc90,b+0x2c5ff68); print('jump item class',s.path(k_),s.supers(k_))
for own,n,t,p in fields(s,k_):
    if t.endswith('Property') and s.i(p+0x50)>=0x1c0 and own not in('Actor','Object'): print('   ',own,n,t,hex(s.i(p+0x50)),val(s,s.q(k_+0x100) or ch,t,p) if False else '')
kids=[c for c in s.objs() if 'Class' in s.cls(c) and 'Property' not in s.cls(c) and s.name(k_) in s.supers(c)]
for c in kids: print('  sub',s.path(c))
for cn in {s.name(c) for c in kids}|{s.name(k_)}:
    for o in s.index().get(cn,[]): print('  inst',s.path(o)[-110:],'1e0',s.f(o+0x1e0),'1e4',s.f(o+0x1e4))
print('found on me',s.native(b+0x2cab20,ch,k_))
def ok(x): return bool(re.fullmatch(r'[A-Z][A-Za-z0-9_ ]{2,30}',x))
for ic in s.index()['InputComponent']:
    if not('Enforcer_C_1' in s.path(ic) or 'PlayerController_0' in s.path(ic)): continue
    for q in(0x168,):
        p,n=s.q(ic+q),s.i(ic+q+8); best=[]
        for st in range(0x20,0x100,8):
            L=[]
            for i in range(n):
                v=s.i(p+i*st+8)
                try: L.append(s.nm(v) if 0<v<400000 and s.i(p+i*st+12)==0 else '')
                except Exception: L.append('')
            best.append((sum(map(ok,L)),st,L))
        x=max(best); print(s.path(ic)[-50:],n,hex(x[1]),x[2])
