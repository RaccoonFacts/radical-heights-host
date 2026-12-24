from watch import *
s=Ctl(); bc,bp=snap(s); N=[]
for b in bc[:12]:
    p=s.q(b+0x3a0); l=loc(s,p); d=struct.pack('<3f',l[0]+1500,l[1],l[2]); nav=len(N)%2==0
    r=s.call(b,'MoveToLocation',d,50.0,1,nav,nav,0,0,1); N.append((b,p,l,nav)); 
    print('nav' if nav else 'direct','result',r,'mode',s.get(s.q(p+0x400),'MovementMode'),'status',s.call(b,'GetMoveStatus'))
for _ in range(3):
    time.sleep(2)
    print([(n[3],round(((loc(s,n[1])[0]-n[2][0])**2+(loc(s,n[1])[1]-n[2][1])**2)**.5),s.call(n[0],'GetMoveStatus')) for n in N])
p=N[1][1]; m=s.q(p+0x400); print('accel cfg',[(x,s.get(m,x)) for x in('MaxWalkSpeed','MaxAcceleration','bRunPhysicsWithNoController','bUseControllerDesiredRotation')])
