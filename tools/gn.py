from watch import *
s=Ctl()
w=s.q(s.base+0x3dac1f8); print('world',hex(w),'vt2',hex(s.q(w+0x28)-s.base), [hex(s.q(s.q(w+0x28)+8*i)-s.base) for i in range(6)])
lv=s.q(w+0x30); u=lv+0xe8
def fs(a):
    p,n=s.q(a),s.i(a+8); return s.m.read_bytes(p,n*2).decode('utf-16le') if hasattr(s,'m') and n else n
print('url',[ (hex(o),fs(u+o)) for o in(0,0x10,0x28,0x38)],'port',s.i(u+0x20))
print('driver',hex(s.q(w+0x38)),'demo',hex(s.q(w+0xc0)))
for o in s.index().get('IpNetDriver',[]): print(hex(o),s.name(o))
