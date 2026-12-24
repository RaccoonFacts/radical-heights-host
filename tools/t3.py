from ctl import *
s=Ctl(); gm=s.one('GameMode_LMS_C'); gs=s.one('GameState_LMS_C'); pc=s.one('ShooterPlayerController'); pawn=s.q(pc+0x3a0)
def loc(p):
    r=s.q(p+0x178); return [round(x) for x in struct.unpack('<3f',s.r(r+0x160,12))]
print('loc',loc(pawn))
for n in('bWaitingForPlayers','bPreGameEnded','bFinalCountdownEnded','PreGameTimeRounded','WaitingForPlayersTimeRounded','RemainingTime','NumAlive','LivePlayers'): print(n,s.get(gs,n))
def bots():
    s.index(True); return {c:len([o for o in l if not s.name(o).startswith('Default__')]) for c,l in s.idx.items() if re.search('BotAI|PlayerSim.*_C$|TASC_Enforcer_C|AIController',c)}
print('before',bots())
s.native(s.base+0x249e10,gm); time.sleep(3)
print('MaxPlayerSimBotCount',s.get(gm,'MaxPlayerSimBotCount'),'NumBots',s.get(gm,'NumBots')); print('after init',bots())
