from watch import *
s=Ctl(); bc,bp=snap(s)
for b in bc[:6]: 
    n=s.i(b+0x610); a=s.q(b+0x608); print('patrol n',n,[s.path(s.q(a+8*i))[-60:] for i in range(min(n,4))],'678',hex(s.q(b+0x678)),'69d',s.r(b+0x698,8).hex())
ix=s.index(True); print({k:len(v) for k,v in ix.items() if re.search('Patrol|BotWay|TargetPoint|Waypoint|AIPoint|NavigationPoint|BotLoc',k)})
