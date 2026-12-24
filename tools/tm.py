from two import *
s=Two(pids()[0]); w,ac=world(s); gs=s.q(w+0x58)
ps=[a for a in ac if a and s.cls(a)=='ShooterPlayerState']; 
fs=[(n,t,p) for o,n,t,p in fields(s,s.q(ps[0]+0x10)) if re.search('team|squad|party',n,re.I) and t.endswith('Property')]
for a in ps[:6]: print([(n,val(s,a,t,p)) for n,t,p in fs])
c=[a for a in ac if a and s.cls(a)=='TASC_Enforcer_C'][5]; v=s.q(c)
f=s.func(c,'ReceiveAnyDamage'); print('recv', f)
print([(hex(o),hex(s.q(v+o)-s.base)) for o in range(0x200,0x900,8) if 0x1f0000<=s.q(v+o)-s.base<0x3f0000])
