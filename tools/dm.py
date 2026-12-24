from two import *
s=Two(pids()[0]); w,ac=world(s); ch=[a for a in ac if a and s.cls(a)=='TASC_Enforcer_C']
c,by=ch[5],ch[6]; gm=s.q(w+0xf8)
s.w(c+0x1144,struct.pack('<f',50)); time.sleep(.6); print('health after write',s.f(c+0x1144))
dt=[o for o in s.index().get('Class',[]) if s.name(o)=='DamageType'][0]
g=s.cdo('GameplayStatics'); print('ret',s.call(g,'ApplyDamage',c,20.0,s.q(by+0x3d0),by,dt),'health',s.f(c+0x1144))
v=s.q(c)
for n in ('TakeDamage',): 
    o=0
print('team A/B',[ (s.i(s.q(x+0x3b8)+0x650),s.nm(0)) for x in(c,by)])
for n in('bFriendlyFire','bAllowFriendlyFire','FriendlyFireDamagePercentage'):
    try: print(n,s.get(gm,n))
    except Exception as e: pass
for o,n,t,p in fields(s,s.q(gm+0x10)):
    if re.search('damage|friend|invul|team',n,re.I) and t.endswith('Property'): print(n,t,hex(s.i(p+0x50)),val(s,gm,t,p))
