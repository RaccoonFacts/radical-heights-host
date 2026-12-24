from watch import *
s=Ctl(); d=s.cdo('IpNetDriver'); v=s.q(d); nd=s.cdo('NetDriver'); vn=s.q(nd)
print('IpNetDriver vt',[(hex(8*i),hex(s.q(v+8*i)-s.base),'*' if s.q(v+8*i)!=s.q(vn+8*i) else '') for i in range(0x1f8//8,0x330//8)])
