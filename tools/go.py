from ctl import *
R=r'C:\Program Files (x86)\Steam\steamapps\common\RNR\ShooterGame\Binaries\Win64'
def launch(extra='-LoadGameDataOnBoot -game -log',dll='mod/rhhost.dll',kill=True):
    if kill:
        for n in('RadicalHeights','BossFault','BKPFrontEnd'): subprocess.run(['taskkill','/F','/IM',n+'.exe'],capture_output=True)
        time.sleep(2)
    subprocess.Popen([R+r'\RadicalHeights.exe']+extra.split(),cwd=R)
    for _ in range(90):
        time.sleep(1)
        try:
            s=Ctl(); s.wnd(); s.index(True)
            if s.one('ShooterPlayerController') and s.one('GameMode_LMS_C'): break
        except Exception: pass
    time.sleep(4); s=Ctl(); s.inject(dll); return s
if __name__=='__main__':
    s=launch(); print('up, bytes at patch',s.r(s.base+0x425aa0,5).hex())
