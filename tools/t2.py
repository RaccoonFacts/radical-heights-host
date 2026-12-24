from ctl import *
s=Ctl(); gm=s.one('GameMode_LMS_C'); pc=s.one('ShooterPlayerController'); ps=s.one('ShooterPlayerState')
s.call(pc,'ServerSetChosenClass',0); s.call(pc,'ServerFullyLoaded')
print('class',s.get(ps,'ChosenClassIndex'),'loaded',s.get(ps,'bIsPlayerLoadedInWorld'),'pawn',s.get(pc,'Pawn'))
if not s.get(pc,'Pawn'):
    s.call(pc,'ServerRestartPlayer'); time.sleep(2); print('restart pawn',s.get(pc,'Pawn'),s.get(pc,'StateName'))
if not s.get(pc,'Pawn'):
    st=s.call(gm,'K2_FindPlayerStart',pc); print('start',st and s.path(st))
    if st:
        p=s.call(gm,'SpawnDefaultPawnFor',pc,st); print('spawned',p and s.path(p))
        if p: s.call(pc,'Possess',p); time.sleep(1); print('pawn',s.get(pc,'Pawn'),s.get(pc,'StateName'))
print('alive',s.get(s.one('GameState_LMS_C'),'NumAlive'),'team',s.get(ps,'TeamNumber'))
