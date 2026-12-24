from watch import *
s=Ctl(); ix=s.index()
w=[]
for l in ix.values():
    for o in l:
        if 'BlueprintGeneratedClass' in s.cls(o) or s.cls(o) in('DynamicClass','Class'):
            sup=[]; c=o
            while c: sup.append(s.name(c)); c=s.q(c+0x30)
            if 'ShooterWeapon' in sup: w.append((s.name(o),sup[1]))
print(len(w),sorted(w))
gm=s.one('GameMode_LMS_C'); v=s.q(gm); print('gm vt',[(hex(8*i),hex(s.q(v+8*i)-s.base)) for i in range(0x7c0//8,0x9a0//8)])
