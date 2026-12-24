# End-to-end test of the installed launcher: host, then a second windowed copy that joins.
import subprocess, time, os
D = r'C:\Program Files (x86)\Steam\steamapps\common\RNR\RadicalHost'
log = os.path.join(D, 'launcher.log')
size = os.path.getsize(log) if os.path.exists(log) else 0
new = lambda: open(log, encoding='utf-8').read()[size:] if os.path.exists(log) else ''
h = subprocess.Popen([D + r'\RadicalHost.exe', '--host'], cwd=D)
while 'Hosting' not in new() and h.poll() is None: time.sleep(1)
g = subprocess.Popen([D + r'\RadicalHost.exe', '--join', '127.0.0.1:7777', '--windowed'], cwd=D)
print('host exit', h.wait(), 'guest exit', g.wait()); print(new())
