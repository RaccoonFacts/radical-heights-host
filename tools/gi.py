from two import *
s=Two(pids()[0]); w,ac=world(s); gi=s.q(w+0x128); print('gi',s.cls(gi))
for o,n,t,p in fields(s,s.q(gi+0x10)):
    if s.i(p+0x50) in range(0x3a0,0x3c0): print('gi',o,n,t,hex(s.i(p+0x50)))
ws=[a for a in ac if a and 'WorldSettings' in s.cls(a)]
for a in ws:
    print('ws',s.cls(a),s.r(a+0x3b0,4)); 
    for o,n,t,p in fields(s,s.q(a+0x10)):
        if s.i(p+0x50) in range(0x3a8,0x3b8): print(o,n,t,hex(s.i(p+0x50)),s.r(p+0x78,4).hex())
for a in ac:
    if a and re.search('PlayerSimC|ShooterPlayerC',s.cls(a)): print(s.cls(a),'ps',hex(s.q(a+0x3b8)),'role',s.r(a+0x120,1),'remote',s.r(a+0x98,1),'hidden/flags',s.r(a+0x150,4).hex()); 
