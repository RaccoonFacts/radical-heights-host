from ctl import *
def loc(s,p):
    r=s.q(p+0x178); return struct.unpack('<3f',s.r(r+0x160,12)) if r else None
def snap(s):
    s.index(True); live=lambda c:[o for o in s.idx.get(c,[]) if not s.name(o).startswith('Default__')]
    gs=s.one('GameState_LMS_C'); gm=s.one('GameMode_LMS_C')
    bc=live('BP_PlayerSimController_C'); bp=[s.q(b+0x3a0) for b in bc]; bp=[p for p in bp if p]
    ch=[o for c,l in s.idx.items() if c.startswith('TASC_') and c.endswith('_C') for o in l if not s.name(o).startswith('Default__') and s.path(o).startswith('/Game/Maps')]
    print(time.strftime('%H:%M:%S'),'state',s.get(gm,'MatchState'),'pregame',s.get(gs,'PreGameTimeRounded'),'final',s.get(gs,'FinalCountdownTimeRounded'),'wait',s.get(gs,'WaitingForPlayersTimeRounded'),'ended',s.get(gs,'bPreGameEnded'),'NumAlive',s.get(gs,'NumAlive'),'bots',len(bc),'botpawns',len(bp),'chars',len(ch),'players',s.get(gs,'PlayerArray'))
    return bc,bp
if __name__=='__main__':
    s=Ctl()
    for a in sys.argv[2:]:
        pc=s.one('ShooterPlayerController'); s.call(pc,a); print('called',a)
    last={}
    for i in range(int(sys.argv[1])):
        bc,bp=snap(s); now={p:loc(s,p) for p in bp}
        if last: 
            mv=[sum((a-b)**2 for a,b in zip(now[p],last[p]))**.5 for p in now if p in last and now[p] and last[p]]
            print('   moved >1m:',sum(m>100 for m in mv),'of',len(mv),'sample',[[round(x) for x in v] for v in list(now.values())[:3]])
        last=now; time.sleep(6)
