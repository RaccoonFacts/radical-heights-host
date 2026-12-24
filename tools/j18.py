import subprocess,time,os
D=r'C:\Program Files (x86)\Steam\steamapps\common\RNR\RadicalHost'; L=D+r'\rhhost.log'; n=os.path.getsize(L) if os.path.exists(L) else 0
subprocess.Popen([D+r'\RadicalHost.exe','--host'],cwd=D)
new=lambda: open(L,errors='replace').read()[n:] if os.path.exists(L) else ''
t=time.time()
while time.time()-t<200 and 'match full' not in new(): time.sleep(2)
time.sleep(28); from j5 import *
focus(); time.sleep(.5); track(lambda:U.keybd_event(0x20,0x39,0,0),lambda:U.keybd_event(0x20,0x39,2,0))
print([l for l in new().split('\n') if re.search('patches|jump|CRASH|EXCEP',l)])
