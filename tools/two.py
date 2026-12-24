from rhx import *
def pids():
    o=subprocess.run(['tasklist','/FI','IMAGENAME eq RadicalHeights.exe','/FO','CSV','/NH'],capture_output=True,text=True).stdout
    return [int(l.split('"')[3]) for l in o.splitlines() if '"' in l]
class Two(Ctl):
    def __init__(s,pid):
        G.__init__(s,pid); s.h=k.OpenProcess(0x0438|0x0002|0x0008|0x0020,False,s.pid); s.idx=None; s.hw=None
def world(s):
    w=s.q(s.base+0x3dac1f8); lv=s.q(w+0x30); a=s.q(lv+0xa0); n=s.i(lv+0xa8)
    return w,[s.q(a+8*i) for i in range(n)]
def summary(s):
    w,ac=world(s); ac=[a for a in ac if a]; c=collections.Counter(s.name(s.q(a+0x10)) for a in ac)
    gs=s.q(w+0x58); print('pid',s.pid,'world',s.name(w),'driver',hex(s.q(w+0x38)),'gs',s.name(gs) if gs else None,'actors',len(ac))
    print('  ',[(x,n) for x,n in c.items() if re.search('Control|Enforcer|State|Pod|Drop|GameMode|Weapon|Fist',x)])
    return w,ac
if __name__=='__main__':
    for p in pids(): summary(Two(p))
