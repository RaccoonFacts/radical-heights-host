from two import *
s=Two(pids()[0]); w,ac=world(s); ch=[a for a in ac if a and s.cls(a)=='TASC_Enforcer_C']
print(sorted(round(s.f(c+0x1144)) for c in ch))
c=min(ch,key=lambda c:s.f(c+0x1144)); print(hex(c),'bCanBeDamaged',s.get(c,'bCanBeDamaged'),'dying',s.r(c+0x1140,1))
for o,n,t,p in fields(s,s.q(c+0x10)):
    if re.search('health|invul|god|armor|shield',n,re.I) and t.endswith('Property'): print(n,t,hex(s.i(p+0x50)),val(s,c,t,p))
