from watch import *
s=Ctl(); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); b=s.base
base,sz=b,0x4b00000
def where(p): return hex(p-b) if b<p<b+sz else None
for ic in s.index()['InputComponent']:
    if not('Enforcer_C_1' in s.path(ic) or 'PlayerController_0' in s.path(ic)): continue
    print(s.path(ic)[-60:])
    for q in(0x120,0x168):
        p,n=s.q(ic+q),s.i(ic+q+8); r=s.r(p,0x80*n); 
        # find stride by locating plausible names
        for st in(0x30,0x38,0x40,0x48,0x50,0x58,0x60,0x68,0x70):
            ns=[]
            for i in range(n):
                for o in(0,4,8,12,16):
                    pass
            for o in(0,4,8,12,16):
                L=[]
                for i in range(n):
                    v=s.i(p+i*st+o)
                    try: L.append(s.nm(v) if 900<v<200000 else '')
                    except Exception: L.append('')
                if sum(bool(re.fullmatch(r'[A-Z][A-Za-z0-9 ]{2,30}',x)) for x in L)>n*.8: print(hex(q),'stride',hex(st),'off',o,L)
