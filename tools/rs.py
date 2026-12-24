from watch import *
s=Ctl(); gm=s.one('GameMode_LMS_C'); 
n=[(k,o) for k,l in s.index().items() for o in l if s.name(o) in('K2_OnRestartPlayer','ServerRestartPlayer','PlayerCanRestart','K2_DestroyActor','FellOutOfWorld') and s.cls(o)=='Function']
for k,o in n: print(s.path(o),hex(s.q(o+0xb0)-s.base))
