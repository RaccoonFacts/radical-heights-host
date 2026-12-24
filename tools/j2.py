from watch import *
s=Ctl(); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); m=s.q(ch+0x400)
print('pawn',s.name(ch),s.cls(ch),'loc',loc(s,ch),'mode',s.get(m,'MovementMode'),'z vel',s.f(m+0x11c))
for o in(ch,m):
    print('==',s.supers(s.q(o+0x10)))
    for own,n,t,p in fields(s,s.q(o+0x10)):
        if re.search('jump|launch|gravity|ledge|vault|climb|mantle|fancy|MaxWalk|crouch',n,re.I):
            if t=='Function': print('  F',own,n,hex(s.q(p+0xb0)-s.base))
            elif t.endswith('Property'): print('  P',own,n,t,hex(s.i(p+0x50)),val(s,o,t,p))
