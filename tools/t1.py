from ctl import *
s=Ctl(); s.inject('mod/bridge.dll')
gm=s.one('GameMode_LMS_C'); pc=s.one('ShooterPlayerController')
print('HasMatchStarted',s.call(gm,'HasMatchStarted'))
print('CanRestart',s.call(gm,'PlayerCanRestart',pc))
c=s.call(gm,'GetDefaultPawnClassForController',pc); print('pawnclass',c and s.path(c))
