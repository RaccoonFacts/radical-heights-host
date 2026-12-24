from go import *
from watch import snap,loc
rm=sys.argv[1] if len(sys.argv)>1 else 'mod/core.dll'; T=int(sys.argv[2]) if len(sys.argv)>2 else 90
try: os.remove('mod/rhhost.log')
except OSError: pass
s=launch(dll=rm); t=time.time(); last={}
while time.time()-t<T:
    time.sleep(7)
    try:
        bc,bp=snap(s); now={p:loc(s,p) for p in bp}; now={p:v for p,v in now.items() if v}
        mv=[((now[p][0]-last[p][0])**2+(now[p][1]-last[p][1])**2)**.5/100 for p in now if p in last]
        if now: print('   heights',round(min(v[2] for v in now.values())),round(max(v[2] for v in now.values())),'walked>1m',sum(m>1 for m in mv),'armed',sum(s.i(p+0xbd8)>0 for p in bp),dict(collections.Counter(s.cls(s.q(s.q(p+0x1120)+0x100)) for p in bp)))
        last=now; print('   minds',dict(collections.Counter(s.cls(s.q(s.q(s.q(c+0x4a8)+0x80)+0x80)) for c in bc)),'guns',sum(s.i(p+0xbd8)>1 for p in bp),'hurt',sum(s.f(p+0x1144)<100 for p in bp),'dead',sum(s.r(p+0x1140,1)[0]&1 for p in bp))
    except Exception as e: print('ERR',repr(e)); break
print(open('mod/rhhost.log').read())
