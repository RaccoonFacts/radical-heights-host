from two import *
R2=R+r'\RadicalHeights.exe'
h=launch(dll='mod/core.dll'); hp=h.pid; print('host',hp)
subprocess.Popen([R2]+'-LoadGameDataOnBoot -game -log -windowed -ResX=960 -ResY=540'.split(),cwd=R)
g=None
for _ in range(90):
    time.sleep(1)
    o=[p for p in pids() if p!=hp]
    if not o: continue
    try:
        g=Two(o[0]); g.wnd(); g.index(True)
        if g.one('ShooterPlayerController') and g.one('GameMode_LMS_C'): break
    except Exception: pass
time.sleep(4); g=Two(g.pid); g.inject('guest/guest.dll'); print('guest',g.pid)
T=int(sys.argv[1]) if len(sys.argv)>1 else 60
for _ in range(T//15):
    time.sleep(15)
    for p in pids():
        try: summary(Two(p))
        except Exception as e: print(p,e)
