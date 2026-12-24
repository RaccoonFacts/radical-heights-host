from watch import *
s=Ctl(); pc=s.one('ShooterPlayerController'); b=[o for o in s.index()['BP_PlayerSimController_C'] if not s.name(o).startswith('Default__')]
for p in [s.q(pc+0x3a0)]+[s.q(x+0x3a0) for x in b[:1]]:
    print(s.name(p),loc(s,p)); 
    for rx in ('^(Role|RemoteRole|CurrentState.*|DefaultState.*|StateMachineComponent|Health.*|bIsSkydiving|.*Sky.*|.*Parachute.*|.*Freeze.*|.*Frozen.*|.*Drop.*|Controller|CharacterMovement|bIsCrouched|CustomTimeDilation)$',): dump(s,p,rx,('Object',))
    cm=s.get(p,'CharacterMovement'); mv=s.q(p+s.i(s.prop(p,'CharacterMovement')[1]+0x50)); dump(s,mv,'^(MovementMode|CustomMovementMode|GravityScale|Velocity|bIsActive|bAutoActivate|MaxWalkSpeed|.*Disab.*|UpdatedComponent)$',('Object',))
    vt,vp=s.prop(mv,'Velocity'); print('vel',struct.unpack('<3f',s.r(mv+s.i(vp+0x50),12)))
    sm=s.q(p+0x1120); dump(s,sm,'.',('Object','ActorComponent'))
dump(s,b[0],'.',('AIController','Controller'))
gs=s.one('GameState_LMS_C'); print(s.get(gs,'bPreGameEnded'))
