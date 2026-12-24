from watch import *
def spawn(s,cls,owner,at):
    gs=s.cdo('GameplayStatics'); w=[o for o in s.index()['World'] if s.name(o)=='worldmap'][0]
    f=s.func(gs,'BeginDeferredActorSpawnFromClass'); 
    tr=struct.pack('<12f',0,0,0,1,*at,0,1,1,1,0)
    a=s.call(gs,'BeginDeferredActorSpawnFromClass',w,cls,tr,1,owner)
    if a: s.call(gs,'FinishSpawningActor',a,tr)
    return a
def give(s,ch,cls):
    a=spawn(s,cls,ch,loc(s,ch))
    if not a: print('no actor'); return
    t,p=s.prop(a,'Instigator'); s.w(a+s.i(p+0x50),struct.pack('<Q',ch)); s.w(a+0xb20,struct.pack('<Q',ch))
    n=s.i(ch+0xbd8); s.w(ch+0xbd8,struct.pack('<i',n+1))
    if n+1>s.i(ch+0xbdc): s.native(s.base+0xe28210,ch+0xbd0,n)
    s.w(s.q(ch+0xbd0)+8*n,struct.pack('<Q',a)); s.call(ch,'OnRep_Inventory'); return a
if __name__=='__main__':
    s=Ctl(); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); gd=s.one('ShooterGameData')
    a=give(s,ch,s.q(gd+0x5b8)); print('weapon',a and s.path(a)); 
    for i in range(6):
        time.sleep(1.5); st=s.q(s.q(ch+0x1120)+0x100); print('cur',s.get(ch,'CurrentWeapon'),'state',s.cls(st),'loc',[round(x) for x in loc(s,ch)],'canmove',s.r(ch+0x1430,2).hex())
