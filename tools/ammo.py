from watch import *
s=Ctl(); bc,bp=snap(s); n=0
for p in bp:
    if s.i(p+0xbd8)>1:
        w=s.q(s.q(p+0xbd0)+8); s.w(w+0xb2c,struct.pack('<i',s.i(w+0x450))); s.call(p,'AdjustAmmoByType',s.r(w+0x448,1)[0],200); n+=1
        if n==1: print('reserve now',s.call(p,'GetAmmoByType',s.r(w+0x448,1)[0]),'clip',s.i(w+0xb2c))
        s.native(s.base+0x2a7da0,p,1)
print('loaded',n)
for i in range(14):
    time.sleep(5)
    print(dict(collections.Counter(s.cls(s.q(s.q(s.q(c+0x4a8)+0x80)+0x80))[15:] for c in bc)),dict(collections.Counter(s.cls(s.q(s.q(p+0x1120)+0x100))[13:] for p in bp)),'cur gun',sum('Fists' not in s.cls(s.q(p+0xc48)) for p in bp),'hurt',sum(s.f(p+0x1144)<100 for p in bp),'dead',sum(s.r(p+0x1140,1)[0]&1 for p in bp),'clips spent',sum(s.i(s.q(s.q(p+0xbd0)+8)+0xb2c)<s.i(s.q(s.q(p+0xbd0)+8)+0x450) for p in bp if s.i(p+0xbd8)>1))
