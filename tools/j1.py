from go import *
from watch import loc
s=launch(dll='mod/core.dll')
while True:
    time.sleep(3); s.index(True); gs=s.one('GameState_LMS_C')
    if s.r(gs+0x525,1)[0]: break
print('match started'); time.sleep(25)
