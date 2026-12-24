from watch import *
s=Ctl(); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); b=s.base
print('off InputComponent',hex(s.i(s.prop(ch,'InputComponent')[1]+0x50)),'jumpscale 11dc',s.f(ch+0x11dc),'mult',s.f(ch+0x9bc),'count b0c',s.r(ch+0xb0c,1)[0])
for o in(ch,pc):
    ic=s.q(o+s.i(s.prop(o,'InputComponent')[1]+0x50)); p,n=s.q(ic+0x168),s.i(ic+0x170); print(s.path(ic),n)
    for i in range(n):
        e=p+i*0xb0; nm=s.nm(s.i(e+8))
        if nm in('Ultimate','Unstuck','CenterMapOnCharacter','ToggleCrouch','Crouch'):
            r=s.r(e,0xb0); print(i,nm); 
            for k_ in range(0,0xb0,16): print('   ',hex(k_),r[k_:k_+16].hex(' ',4), [hex(x-b) if b<x<b+0x4b00000 else '' for x in struct.unpack('<2Q',r[k_:k_+16])])
