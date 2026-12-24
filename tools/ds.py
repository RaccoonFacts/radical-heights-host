from watch import *
s=Ctl(); bc,bp=snap(s); c=bc[0]; p=s.q(c+0x3a0)
def st(o): i=s.i(o+0xc); return hex(s.i(s.q(s.base+0x3ca7f20)+24*i+8)&0xffffffff), s.q(s.q(s.base+0x3ca7f20)+24*i)==o, s.r(o+0x150,1).hex()
print('before',st(c)); s.call(c,'K2_DestroyActor'); time.sleep(1); print('after',st(c),'pawn',hex(s.q(c+0x3a0)),st(p)); snap(s)
print(s.name(s.func(c,'K2_DestroyActor')), hex(s.q(s.func(c,'K2_DestroyActor')+0xb0)-s.base))
