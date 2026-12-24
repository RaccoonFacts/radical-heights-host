from rhx import *
s=launch(dll='mod/core.dll')
for i in range(60):
    time.sleep(2); t=open('mod/rhhost.log').read()[-3000:]
    if 'loot spots' in t or 'characters=' in t: break
time.sleep(3); f=export(s,'RH_Listen'); print('export',hex(f or 0)); print('listen ->',s.native(f,7777))
time.sleep(2); print(subprocess.run('netstat -ano -p UDP | findstr %d'%s.pid,shell=True,capture_output=True,text=True).stdout)
