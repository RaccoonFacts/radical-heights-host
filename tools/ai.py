from two import *
s=Two(pids()[0]); s.index(True); I=s.index()
b=s.q(s.cdo('ShooterAIState'))
for k in('Reload','FleeToSafeZone','Patrolling','EngageTarget'):
    o=s.cdo('ShooterAIState_'+k); v=s.q(o); print(k,[(hex(x),hex(s.q(v+x)-s.base)) for x in range(0x200,0x260,8)],[(n,hex(s.i(q+0x50))) for _,n,t,q in fields(s,s.q(o+0x10)) if t.endswith('Property')])
print('base',[(hex(x),hex(s.q(b+x)-s.base)) for x in range(0x200,0x260,8)])
