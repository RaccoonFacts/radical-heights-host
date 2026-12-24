from two import *
s=Two(pids()[0]); s.index(True); I=s.index()
for k in('Reload','GetLoot','GameStart'):
    o=s.cdo('ShooterAIFSM_'+k); v=s.q(o); print(k,[(hex(x),hex(s.q(v+x)-s.base)) for x in range(0x200,0x248,8)])
for c in I['BP_PlayerSimController_C']:
    ch=s.q(c+0x3a0) if 'Default' not in s.name(c) else 0
    if not ch or s.r(ch+0x1140,1)[0]&1: continue
    h=s.q(c+0x4a8); m=s.q(h+0x80); w=s.q(ch+0xc48); u=s.q(s.q(ch+0x1120)+0x100)
    print(s.cls(m)[13:],s.cls(s.q(m+0x80)) if s.q(m+0x80) else None,s.cls(w),'clip',s.i(w+0xb2c),'/',s.i(w+0x450),'type',s.r(w+0x448,1)[0],'body',s.cls(u)[13:],'spare',s.call(ch,'GetAmmoByType',s.r(w+0x448,1)[0]))
