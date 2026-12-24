from two import *
s=Two(pids()[0]) ; 
for p in pids():
    t=Two(p); w,_=world(t)
    if t.q(w+0x38): s=t
w,ac=world(s); gm=s.q(w+0xf8); pc=[a for a in ac if a and s.cls(a)=='ShooterPlayerController'][0]
bots=[a for a in ac if a and s.cls(a)=='BP_PlayerSimController_C']
print('matchstate',s.get(gm,'MatchState'),'pregameEnded',s.r(s.q(w+0x58)+0x525,1),'pc pawn',hex(s.q(pc+0x3a0)),'state',s.nm(s.i(pc+0x3a8)) , 'acknowledged')
for n in('DefaultPawnClass','NumPlayers','NumBots','bDelayedStart'): 
    try: print(n,s.get(gm,n))
    except Exception as e: print(n,e)
f=s.q(s.q(gm)+0x868); print('restart slot rva',hex(f-s.base))
s.native(s.base+0x252ec0,gm,bots[0]); print('bot pawn after restart',hex(s.q(bots[0]+0x3a0)))
s.native(s.base+0x252ec0,gm,pc); print('pc pawn after restart',hex(s.q(pc+0x3a0)))
time.sleep(1); summary(s)
