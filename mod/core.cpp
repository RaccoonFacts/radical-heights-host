// Radical Heights host mod: makes the game safe to run as host+player.
#include "bridge.cpp"
#include <string.h>
#include <stdarg.h>
#include <stdlib.h>
#include <math.h>
#include <wchar.h>
#include <wctype.h>
static BYTE* B; static BYTE* cave; static int cn;
static bool Near(){
    for(UINT64 a=((UINT64)B-0x100000)&~0xFFFFull; a>(UINT64)B-0x70000000ull; a-=0x10000)
        if((cave=(BYTE*)VirtualAlloc((void*)a,0x1000,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE))) return true;
    return false;
}
static void Jmp(BYTE*at,BYTE*to){ at[0]=0xE9; *(INT32*)(at+1)=(INT32)(to-(at+5)); }
static bool Hook(BYTE*f,BYTE*s){
    DWORD o; if(!VirtualProtect(f,5,PAGE_EXECUTE_READWRITE,&o)) return false;
    Jmp(f,s); VirtualProtect(f,5,o,&o); FlushInstructionCache(GetCurrentProcess(),f,5); return true;
}
// Skip a "tell the server" call when this object already lives on the server (Role==Authority).
static bool SkipOnHost(UINT32 rva){
    BYTE*f=B+rva; if(f[0]!=0x48||f[1]!=0x89||f[3]!=0x24) return false; // 5-byte mov [rsp+x],reg
    BYTE*s=cave+cn; cn+=32;
    const BYTE chk[]={0x80,0xB9,0x20,0x01,0,0,3,0x75,1,0xC3};
    memcpy(s,chk,10); memcpy(s+10,f,5); Jmp(s+15,f+5);
    return Hook(f,s);
}
// The public client had "if I am the server, simulate movement" removed. Put it back.
static bool RestoreServerMovement(){
    BYTE*f=B+0x2e5e53; const BYTE want[]={0x40,0x84,0xED,0x74,0x22}; if(memcmp(f,want,5)) return false;
    BYTE*s=cave+cn; cn+=64; BYTE*p=s;
    const BYTE a[]={0x48,0x8B,0x87,0x98,1,0,0,      // mov rax,[rdi+198h]  CharacterOwner
                    0x80,0xB8,0x20,1,0,0,3,         // cmp byte [rax+120h],3
                    0x75,20,                        // jne original
                    0x48,0x8B,0x07, 0x0F,0x28,0xCE, 0x48,0x8B,0xCF, // rax=vtbl, xmm1=dt, rcx=this
                    0xFF,0x90,0x70,8,0,0};          // call PerformMovement
    memcpy(p,a,sizeof a); p+=sizeof a; Jmp(p,B+0x2e5e7a); p+=5;
    const BYTE b[]={0x40,0x84,0xED,0x74,5};
    memcpy(p,b,5); p+=5; Jmp(p,B+0x2e5e58); p+=5; Jmp(p,B+0x2e5e7a);
    if(!Hook(f,s)) return false;
    // Bots: simulate any host-owned character unless a remote player drives it (RemoteRole==AutonomousProxy).
    f=B+0x2e5c95; s=cave+cn; cn+=64; p=s;
    const BYTE c[]={0x84,0xC0,0x75,25, 0x48,0x8B,0x87,0x98,1,0,0, 0x80,0xB8,0x20,1,0,0,3, 0x75,14, 0x80,0xB8,0x98,0,0,0,2, 0x74,5};
    memcpy(p,c,sizeof c); p+=sizeof c; Jmp(p,B+0x2e5cef); p+=5;
    const BYTE t8[]={0xF6,0x87,0x60,2,0,0,8}; memcpy(p,t8,7); p+=7; Jmp(p,B+0x2e5ca0);
    return Hook(f,s);
}

// PlayerController::IsLocalController is hard-coded to "yes". On a host, players joined over the network (RemoteRole==AutonomousProxy) are not local.
static bool FixIsLocal(){
    BYTE*f=B+0x15d1a30; const BYTE want[]={0xC6,0x81,0xC0,6,0,0,1,0xB0,1,0xC3}; if(memcmp(f,want,10)) return false;
    BYTE*s=cave+cn; cn+=32; const BYTE a[]={0x80,0xB9,0x98,0,0,0,2, 0x0F,0x95,0xC0, 0x88,0x81,0xC0,6,0,0, 0xC3}; // cmp [rcx+98h],2; setne al; mov [rcx+6C0h],al; ret
    memcpy(s,a,sizeof a); return Hook(f,s);
}
// Actor::GetNetMode in the public client says "client" whenever a net driver exists. Hosts have no ServerConnection: say "listen server".
static bool FixNetMode(){
    BYTE*f=B+0x11d3191; const BYTE want[]={0xB8,3,0,0,0}; if(memcmp(f,want,5)) return false;
    BYTE*s=cave+cn; cn+=32; const BYTE a[]={0x48,0x83,0x78,0x78,0, 0xB8,3,0,0,0, 0x75,5, 0xB8,2,0,0,0}; // cmp [rax+78h],0; mov eax,3; jne +5; mov eax,2
    memcpy(s,a,sizeof a); Jmp(s+sizeof a,f+5); return Hook(f,s);
}
// Jumping was switched off for this game: the jump code asks a "jump ability" for its strength and nobody has one. Use our own strength then.
static bool RestoreJump(){
    BYTE*f=B+0x2c142f; const BYTE want[]={0xFE,0x83,0x0C,0x0B,0,0}; if(memcmp(f,want,6)) return false;
    BYTE*s=cave+cn; cn+=64; BYTE*p=s; *(float*)(s+48)=464.f; // about 1.1 m high
    const BYTE a[]={0x0F,0x57,0xC0, 0x0F,0x2F,0xF0, 0x77,11, 0xF3,0x0F,0x10,0x35,0,0,0,0, 0x0F,0x28,0xFE}; // xmm0=0; if(xmm6<=0){ xmm6=[strength]; xmm7=xmm6; }
    memcpy(p,a,sizeof a); *(INT32*)(p+12)=(INT32)(s+48-(p+16)); p+=sizeof a; memcpy(p,want,6); p+=6; Jmp(p,f+6); return Hook(f,s);
}
// ---------------------------------------------------------------- engine access
typedef UINT64 U; 
template<class T> static T& At(U a,U o){ return *(T*)(a+o); }
static const char* Nm(U o){ // object name (ansi)
    static char buf[8][128]; static int k; char*b=buf[k=(k+1)&7]; b[0]=0; if(!o) return b;
    int id=At<int>(o,0x18); U t=At<U>((U)B,0x3c9f658); U e=At<U>(At<U>(t,8*(id>>14)),8*(id&0x3fff)); if(!e) return b;
    if(At<BYTE>(e,0)&1){ wchar_t*w=(wchar_t*)(e+16); int i=0; for(;w[i]&&i<127;i++) b[i]=(char)w[i]; b[i]=0; } else lstrcpynA(b,(char*)(e+16),127);
    return b;
}
static U Cls(U o){ return o?At<U>(o,0x10):0; }
static bool IsA(U o,const char*n){ for(U c=Cls(o);c;c=At<U>(c,0x30)) if(!strcmp(Nm(c),n)) return true; return false; }
static U Func(U o,const char*n){ for(U c=Cls(o);c;c=At<U>(c,0x30)) for(U p=At<U>(c,0x38);p;p=At<U>(p,0x28)) if(!strcmp(Nm(p),n)) return p; return 0; }
static int Off(U st,const char*n){ for(U c=st;c;c=At<U>(c,0x30)) for(U p=At<U>(c,0x38);p;p=At<U>(p,0x28)) if(!lstrcmpiA(Nm(p),n)) return At<int>(p,0x50); return -1; } // names ignore case, as in the engine
static void PE(U o,U f,void*p){ ((void(*)(U,U,void*))At<U>(At<U>(o,0),0x1c8))(o,f,p); }
struct Call{ U o,f; alignas(16) BYTE b[1024]; Call(U o_,const char*n):o(o_),f(Func(o_,n)){ memset(b,0,sizeof b); }
    template<class T> Call& Arg(const char*n,T v){ int x=f?Off(f,n):-1; if(x>=0) memcpy(b+x,&v,sizeof v); return *this; }
    U Go(){ if(!f) return 0; PE(o,f,b); int x=Off(f,"ReturnValue"); return x>=0?*(U*)(b+x):0; } };
static U FindObj(const char*n){ U a=At<U>((U)B,0x3ca7f20); int c=At<int>((U)B,0x3ca7f2c); for(int i=0;i<c;i++){ U o=At<U>(a,24*(U)i); if(o&&!strcmp(Nm(o),n)) return o; } return 0; }
static U FindClass(const char*n){ U a=At<U>((U)B,0x3ca7f20); int c=At<int>((U)B,0x3ca7f2c); for(int i=0;i<c;i++){ U o=At<U>(a,24*(U)i); if(o&&!strcmp(Nm(o),n)&&strstr(Nm(Cls(o)),"Class")&&!strstr(Nm(Cls(o)),"Property")) return o; } return 0; }
static U World(){ return At<U>((U)B,0x3dac1f8); }
// ---------------------------------------------------------------- settings + log
static wchar_t g_dir[MAX_PATH]; 
static void Log(const char*f,...){ char s[600]; va_list v; va_start(v,f); int n=wvsprintfA(s,f,v); va_end(v); lstrcpyA(s+n,"\r\n");
    wchar_t p[MAX_PATH]; lstrcpyW(p,g_dir); lstrcatW(p,L"rhhost.log"); HANDLE h=CreateFileW(p,FILE_APPEND_DATA,3,0,OPEN_ALWAYS,0,0); DWORD w; WriteFile(h,s,n+2,&w,0); CloseHandle(h); }
static int Cfg(const wchar_t*k,int d){ wchar_t p[MAX_PATH]; lstrcpyW(p,g_dir); lstrcatW(p,L"rhhost.ini"); return GetPrivateProfileIntW(L"Host",k,d,p); }
// ---------------------------------------------------------------- game glue
struct Xf{ float q[4],t[4],s[4]; };
static U g_gps,g_data,g_ready; static U g_lastWorld; static DWORD g_since; 
static U Spawn(U w,U cls,U owner,float*at){
    Xf x={{0,0,0,1},{at[0],at[1],at[2],0},{1,1,1,0}};
    Call c(g_gps,"BeginDeferredActorSpawnFromClass"); c.Arg("WorldContextObject",w).Arg("ActorClass",cls).Arg("SpawnTransform",x).Arg("CollisionHandlingOverride",(BYTE)1).Arg("Owner",owner);
    U a=c.Go(); if(a){ Call f(g_gps,"FinishSpawningActor"); f.Arg("Actor",a).Arg("SpawnTransform",x).Go(); } return a;
}
static float* Loc(U a){ return (float*)(At<U>(a,0x178)+0x160); }
static U Give(U w,U ch,U cls){
    U a=Spawn(w,cls,ch,Loc(ch)); if(!a) return 0;
    int io=Off(Cls(a),"Instigator"); if(io>0) At<U>(a,io)=ch; At<U>(a,0xb20)=ch;
    int n=At<int>(ch,0xbd8)++; if(n+1>At<int>(ch,0xbdc)) ((void(*)(U,int))(B+0xe28210))(ch+0xbd0,n);
    At<U>(At<U>(ch,0xbd0),8*(U)n)=a; Call(ch,"OnRep_Inventory").Go();
    if(!At<U>(ch,0xc48)){ At<U>(ch,0xb30)=a; Call(ch,"OnRep_ServerEquippedWeapon").Go(); } return a;
}
static float D2(float*a,float*b){ float x=a[0]-b[0],y=a[1]-b[1]; return x*x+y*y; }
static bool Landed(U ch){ U m=At<U>(ch,0x400); float v=m?At<float>(m,0x11c):1; return v>-1&&v<1&&Loc(ch)[2]<40000; }
static bool Dying(U ch){ return At<BYTE>(ch,0x1140)&1; }
struct Spot{ U o; int idx; DWORD used; }; static Spot g_loot[2048]; static int g_nl;
static U g_guns[40]; static int g_ng; static U g_dt;
static bool Live(Spot&s){ U a=At<U>((U)B,0x3ca7f20); return At<U>(a,24*(U)s.idx)==s.o&&!(At<UINT32>(a,24*(U)s.idx+8)&0x20000000)&&At<U>(s.o,0x178); }
static void Scan(){
    static const char* G[]={"Weap_1911_C","Weap_AK74U_C","Weap_FAL_C","Weap_HiPower_C","Weap_HiTec_C","Weap_M12_C","Weap_M14_C","Weap_M16_C","Weap_PPK_C","Weap_Python_C","Weap_SteyrAUG_C","Weap_TEC9_C","Weap_Uzi_C","Weap_Ithaca37_C","Weap_Spas12_C","Weap_1887_C","Weap_Dragunov_C"};
    static const char* S[]={"LootBoxPickup_C","LootBoxPickup_Ammo_C","BP_weapon_vending_machine_C","BP_gear_vendingmachine_C"};
    U a=At<U>((U)B,0x3ca7f20); int c=At<int>((U)B,0x3ca7f2c); g_nl=g_ng=0; g_dt=0;
    for(int i=0;i<c;i++){ U o=At<U>(a,24*(U)i); if(!o) continue; const char*cn=Nm(Cls(o));
        for(const char*s:S) if(!strcmp(cn,s)&&!strstr(Nm(o),"Default__")&&g_nl<2048) g_loot[g_nl++]={o,i,0};
        if(strstr(cn,"Class")&&!strstr(cn,"Property")){ const char*n=Nm(o); if(!strcmp(n,"DamageType")) g_dt=o; for(const char*g:G) if(!strcmp(n,g)&&g_ng<40) g_guns[g_ng++]=o; } }
    Log("loot spots=%d guns=%d",g_nl,g_ng);
}
static U Mind(U c){ U h=At<U>(c,0x4a8); h=h?At<U>(h,0x80):0; return h?At<U>(h,0x80):0; }
struct Fighter{ U ch; DWORD next; bool firing; DWORD reload; U w; DWORD last; }; static Fighter g_f[512];
static Fighter& Fi(U ch){ for(auto&f:g_f){ if(f.ch==ch) return f; if(!f.ch){ f.ch=ch; f.next=0; f.firing=false; return f; } } return g_f[511]; }
static int g_acc=35,g_hits;
static void Load(U ch,U w,int spare){ int clip=At<int>(w,0x450); if(clip<=0) return; At<int>(w,0xb2c)=clip; if(spare) Call(ch,"AdjustAmmoByType").Arg("TypeToAdjust",At<BYTE>(w,0x448)).Arg("AmmoAmount",spare).Go(); }
static U NewGun(U ch){ U k=0; for(int t=0;t<20;t++){ k=g_guns[rand()%g_ng]; bool has=false; for(int i=0;i<At<int>(ch,0xbd8);i++) has|=Cls(At<U>(At<U>(ch,0xbd0),8*(U)i))==k; if(!has) break; } return k; } // never the same gun twice
static void TellKiller(U victimPc,U killer); static void Hurt(U v,U by,float dmg){ Call(g_gps,"ApplyDamage").Arg("DamagedActor",v).Arg("BaseDamage",dmg).Arg("EventInstigator",At<U>(by,0x3d0)).Arg("DamageCauser",by).Arg("DamageTypeClass",g_dt).Go(); g_hits++; }
// The dedicated server used to resolve bot shots and everybody's punches. Do it here.
static void Fight(U ch,U*chs,int nc,bool bot,DWORD now){
    U sm=At<U>(ch,0x1120),st=sm?At<U>(sm,0x100):0,w=At<U>(ch,0xc48),c=At<U>(ch,0x3d0); if(!st||!w||!c) return;
    char sn[64]; lstrcpynA(sn,Nm(Cls(st)),64); bool punch=!strcmp(sn,"ShooterState_QuickMelee"),fire=bot&&!strcmp(sn,"ShooterState_UpperBody_Fire"); bool fists=strstr(Nm(Cls(w)),"Fists")!=0; if(fists&&fire){ punch=true; fire=false; }
    Fighter&f=Fi(ch); if(f.firing&&!fire){ f.firing=false; Call(w,"NetMultiCastSimulateWeaponFire").Arg("OnOff",(BYTE)0).Go(); }
    if((!punch&&!fire)||now<f.next) return;
    float range=punch?250.f:At<float>(w,0x860); bool sg=IsA(w,"ShooterWeapon_Shotgun"); if(!punch) range=sg?1800.f:6000.f; float*l=Loc(ch),yaw=At<float>(At<U>(ch,0x178),0x194)*0.0174533f,fx=cosf(yaw),fy=sinf(yaw);
    U v=0; float bd=range*range; for(int i=0;i<nc;i++){ U o=chs[i]; if(o==ch||Dying(o)||At<float>(o,0x1144)<=0) continue; float*q=Loc(o),d=D2(l,q)+(l[2]-q[2])*(l[2]-q[2]); if(d>=bd) continue;
        float len=sqrtf(D2(l,q))+1; if(len>120&&((q[0]-l[0])*fx+(q[1]-l[1])*fy)/len<(punch?0.3f:0.85f)) continue; bd=d; v=o; }
    if(punch){ f.next=now+900; if(v) Hurt(v,ch,20.f); return; }
    if(!v){ f.next=now+250; return; }
    if(!(BYTE)Call(c,"LineOfSightTo").Arg("Other",v).Go()){ f.next=now+300; return; }
    int clip=At<int>(w,0xb2c); if(clip<=0){ f.next=now+2500; Load(ch,w,0); return; }
    float tbs=At<float>(w,0x460); if(tbs<0.05f) tbs=0.1f; int shots=tbs<0.25f?(int)(0.25f/tbs+0.5f):1; if(shots>clip) shots=clip; f.next=now+(DWORD)(tbs*1000<240?240:tbs*1000);
    if(!f.firing){ f.firing=true; Call(w,"NetMultiCastSimulateWeaponFire").Arg("OnOff",(BYTE)1).Go(); }
    At<int>(w,0xb2c)=clip-shots; int hit=0; float chance=g_acc*(1.f-0.8f*sqrtf(bd)/range); for(int i=0;i<shots;i++) if(rand()%100<chance) hit++;
    if(hit) Hurt(v,ch,(float)(hit*At<int>(w,0x870)*(sg?4:1)));
}
// A human's shot: the client build plays it but the server had to score it. Use the real camera ray.
struct V3{ float x,y,z; };
static void Shoot(U ch,U*chs,int nc,DWORD now){
    U w=At<U>(ch,0xc48),c=At<U>(ch,0x3d0); if(!w||!c||At<int>(w,0x450)<=0) return; Fighter&f=Fi(ch); const char*sn=Nm(Cls(At<U>(At<U>(ch,0x1120),0x100)));
    int clip=At<int>(w,0xb2c),per=At<int>(w,0x450); bool rl=strstr(sn,"Reload")!=0;
    if((rl||clip<=0||(f.reload&&f.w==w))&&clip<per){ if(!f.reload) f.reload=now; else if(now-f.reload>1500){ f.reload=0; int have=(int)Call(ch,"GetAmmoByType").Arg("TypeToCheck",At<BYTE>(w,0x448)).Go(),n=per-clip; if(n>have) n=have;
        if(n>0){ At<int>(w,0xb2c)=clip+n; Call(ch,"AdjustAmmoByType").Arg("TypeToAdjust",At<BYTE>(w,0x448)).Arg("AmmoAmount",-n).Go(); Log("PLAYER reloaded %d",n); } } } else f.reload=0;
    DWORD lf=(DWORD)Call(w,"GetLastFireTime").Arg("ModeIndex",0).Go(); if(f.w!=w){ f.w=w; f.last=lf; return; } if(lf==f.last) return;
    float dt=*(float*)&lf-*(float*)&f.last; f.last=lf; if(clip<=0) return; float tbs=At<float>(w,0x460); if(tbs<0.05f) tbs=0.1f; int shots=dt<0.5f?(int)(dt/tbs+0.5f):1; if(shots<1) shots=1; if(shots>clip) shots=clip; At<int>(w,0xb2c)=clip-shots;
    V3 o,r; bool far_=At<BYTE>(c,0x98)==2;
    if(far_){ // friend over the network: no camera here, rebuild the over-the-shoulder view from where they look
        static int cr_=-1; if(cr_<0) cr_=Off(Cls(c),"ControlRotation"); if(cr_<0) return; r=At<V3>(c,cr_); float p=r.x*0.0174533f,y=r.y*0.0174533f; float*l=Loc(ch);
        o.x=l[0]-sinf(y)*35-cosf(y)*cosf(p)*225; o.y=l[1]+cosf(y)*35-sinf(y)*cosf(p)*225; o.z=l[2]+69-sinf(p)*225; }
    else { int po=Off(Cls(c),"PlayerCameraManager"); U cam=po>0?At<U>(c,po):0; if(!cam) return; Call cl(cam,"GetCameraLocation"),cr(cam,"GetCameraRotation"); cl.Go(); cr.Go();
        o=*(V3*)(cl.b+Off(cl.f,"ReturnValue")); r=*(V3*)(cr.b+Off(cr.f,"ReturnValue")); }
    float P=r.x*0.0174533f,Y=r.y*0.0174533f,dx=cosf(P)*cosf(Y),dy=cosf(P)*sinf(Y),dz=sinf(P);
    bool sg=IsA(w,"ShooterWeapon_Shotgun"); float range=At<float>(w,0x860); range=sg?2500.f:15000.f; U v=0; float bt=range,bz=0;
    for(int i=0;i<nc;i++){ U q=chs[i]; if(q==ch||At<float>(q,0x1144)<=0) continue; float*l=Loc(q),ex=l[0]-o.x,ey=l[1]-o.y,h=sqrtf(ex*ex+ey*ey),t=ex*dx+ey*dy+(l[2]-o.z)*dz; if(t<50||t>bt||h<1) continue;
        float s=(ex*cosf(Y)+ey*sinf(Y)); if(s<=0) continue; float side=fabsf(-ex*sinf(Y)+ey*cosf(Y)),z=o.z+tanf(P)*s-l[2],pad=sg?35+t*0.04f:42; if(side>pad||z>105||z<-105) continue; bt=t; v=q; bz=z; }
    if(!v||!(BYTE)Call(c,"LineOfSightTo").Arg("Other",v).Go()) return;
    if(sg) shots*=7; float d=(float)At<int>(w,0x870)*shots; float a=At<float>(w,0x858),e=At<float>(w,0x85c); if(e>a&&bt>a){ float k=(bt-a)/(e-a); if(k>1) k=1; d+=(At<int>(w,0x878)*shots-d)*k; } if(bz>62&&!sg){ float hm=At<float>(w,0x894); d*=hm>1?hm:1.5f; }
    float hp=At<float>(v,0x1144); Hurt(v,ch,d); Log(far_?"FRIEND hit for %d: hp %d -> %d%s":"PLAYER hit for %d: hp %d -> %d%s",(int)d,(int)hp,(int)At<float>(v,0x1144),bz>62?" (head)":"");
}
static DWORD g_started; static int g_late=120; static int g_kills; static bool g_won; static DWORD g_wt;
static U g_dead[512]; static int g_nd; static void(*g_restart)(U,U);
static void OneLife(U gm,U c){ for(int i=0;i<g_nd;i++) if(g_dead[i]==c) return; g_restart(gm,c); }
static void HookRestart(U gm){ U*s=(U*)(At<U>(gm,0)+0x868); if(*s==(U)OneLife) return; if(*s!=(U)B+0x252ec0){ Log("restart slot not as expected"); return; }
    g_restart=(void(*)(U,U))*s; DWORD o; VirtualProtect(s,8,PAGE_READWRITE,&o); *s=(U)OneLife; VirtualProtect(s,8,o,&o); }
static void(*g_end)(U); static bool g_endok; static DWORD g_nt; 
static void EndGate(U gm){ if(g_endok){ Log("match over, showing the ending"); g_end(gm); return; } static DWORD l; if(GetTickCount()-l>10000){ l=GetTickCount(); Log("early match end ignored"); } }
static void HookEnd(U gm){ U*s=(U*)(At<U>(gm,0)+0x678); if(*s==(U)EndGate) return; g_end=(void(*)(U))*s; DWORD o; VirtualProtect(s,8,PAGE_READWRITE,&o); *s=(U)EndGate; VirtualProtect(s,8,o,&o); }
static void Kill(U gm,U ch){
    U c=At<U>(ch,0x3d0),ps=At<U>(ch,0x3b8),k=At<U>(ch,0x3c8); U kp=k&&IsA(k,"Controller")?At<U>(k,0x3a0):0; struct{U a,b,c[4];} de={0,g_dt};
    struct V{float x,y,z;} l={Loc(ch)[0],Loc(ch)[1],Loc(ch)[2]};
    Call(gm,"Killed").Arg("KillingDamage",100.f).Arg("Killer",k).Arg("KilledPlayer",c).Arg("KilledPawn",ch).Arg("DamageEvent",de).Arg("DamageCauser",kp).Go();
    Call(ch,"NetMulticastDeath").Arg("KillingDamage",100.f).Arg("DamageEvent",de).Arg("InstigatingPawn",kp).Arg("DamageCauserLocation",l).Arg("Seed",(int)GetTickCount()).Arg("DeadManPlayerState",ps).Go();
        if(c&&g_nd<512) g_dead[g_nd++]=c;
    g_kills++; Log("death #%d: %s killed by %s",g_kills,Nm(ch),kp?Nm(kp):"nobody"); TellKiller(c,k&&k!=c?k:0);
}
// ---- closing zones: the game kept the schedule and the map/HUD side, but not the clock that drives it
static int g_ph; static DWORD g_zt; static bool g_warn; static int g_zsp=100;
static BYTE& Z(U gs,int i){ return At<BYTE>(At<U>(gs,0x878)+0xa0*(U)i,8); }
static int ZoneAt(U gs,float*l){ U z=0; float v[4]={l[0],l[1],l[2],0}; if(!((bool(*)(U,float*,U*))(B+0x245f30))(gs,v,&z)||!z) return -1; return (int)((z-At<U>(gs,0x878))/0xa0); }
static int Open(U gs){ int n=0; for(int i=0;i<64;i++) n+=Z(gs,i)==0; return n; }
static bool Joined(U gs,int skip){ bool seen[64]={}; int st[64],sp=0,cnt=0,tot=0; for(int i=0;i<64;i++) if(i!=skip&&Z(gs,i)==0){ tot++; if(!sp&&!cnt){ st[sp++]=i; seen[i]=true; cnt=1; } }
    while(sp){ int k=st[--sp],x=k%8,y=k/8; int nb[4]={x?k-1:-1,x<7?k+1:-1,y?k-8:-1,y<7?k+8:-1}; for(int q:nb) if(q>=0&&q!=skip&&!seen[q]&&Z(gs,q)==0){ seen[q]=true; cnt++; st[sp++]=q; } } return cnt==tot; }
static void Pick(U gs){ int best[64],nb=0,bs=-1; for(int i=0;i<64;i++){ if(Z(gs,i)||!Joined(gs,i)) continue; int x=i%8,y=i/8,s=0; s+=!x||Z(gs,i-1); s+=x==7||Z(gs,i+1); s+=!y||Z(gs,i-8); s+=y==7||Z(gs,i+8);
        if(s>3) s=3; if(s<1) continue; if(s>bs){ bs=s; nb=0; } if(s>=bs) best[nb++]=i; } if(nb) Z(gs,best[rand()%nb])=1; }
static void ZonesTick(U gs,U*chs,int nc,DWORD now){
    U cfg=gs+0x6b0,sch=At<U>(cfg,0x60); int n=At<int>(cfg,0x68); if(At<int>(gs,0x880)!=64||!sch||n<1) return;
    if(g_ph<0){ g_ph=0; g_warn=false; g_zt=now+(DWORD)(At<float>(cfg,0x20)*60000*100/g_zsp); Log("zones: %d rounds, speed %d%%",n,g_zsp); }
    int left=(int)(g_zt-now)/1000;
    if(left<=0){
        int shut=0; for(int i=0;i<64;i++) if(Z(gs,i)==1){ Z(gs,i)=2; shut++; }
        int op=Open(gs); if(op<=1&&!shut) return;
        int r=g_ph<n?g_ph:n-1,want=At<int>(sch,12*(U)r+4)*2; if(want>op-1) want=op-1; for(int i=0;i<want;i++) Pick(gs);
        float m=At<float>(sch,12*(U)r); g_zt=now+(DWORD)(m*60000*100/g_zsp); g_ph++; left=(int)(g_zt-now)/1000;
        Call(gs,"OnRep_Zones").Go(); Log("zones: round %d, %d shut, %d warned, %d still open, next in %ds",g_ph,shut,want,Open(gs),left); }
    if(At<int>(gs,0x8fc)!=left&&left>0){ At<int>(gs,0x8fc)=left; Call(gs,"OnRep_WarningTimer").Go(); }
    static DWORD lb; if(now-lb<1000) return; lb=now; float dmg=g_ph<4?1.f:g_ph<7?2.f:g_ph<10?4.f:8.f;
    if(g_won) return; for(int i=0;i<nc;i++) if(!Dying(chs[i])){ int z=ZoneAt(gs,Loc(chs[i])); if(z>=0&&Z(gs,z)==2) Call(g_gps,"ApplyDamage").Arg("DamagedActor",chs[i]).Arg("BaseDamage",dmg).Arg("DamageTypeClass",g_dt).Go(); }
}
#include "net.cpp"
// A remote player's character is left with movement "None" at the drop point; let it fall. Runs on both ends.
static int o_mode=-1;
static void Release(U ch,const char*who){ U m=At<U>(ch,0x400); if(!m||!At<U>(ch,0xc48)) return; if(o_mode<0) o_mode=Off(Cls(m),"MovementMode"); if(o_mode<0||At<BYTE>(m,o_mode)) return;
    Call(m,"SetMovementMode").Arg("NewMovementMode",(BYTE)3).Arg("NewCustomMode",(BYTE)0).Go(); Log("%s released to fall, mode now %d",who,At<BYTE>(m,o_mode)); }
static wchar_t g_name[32]; static wchar_t g_join[128]; static int g_js; static DWORD g_jt;
static void JoinTick(U w){ // guest: wait for the game to finish loading, then connect to the host
    DWORD now=GetTickCount(); if(!g_jt) g_jt=now; U gm=At<U>(w,0xf8),d=At<U>(w,0x38); static DWORD l;
    static U lw; if(w!=lw){ lw=w; g_jt=now; } // our own copy of the map is loaded: (re)connect. Covers the first join, a host that is not up yet, and the next match.
    if(gm&&(IsA(gm,"ShooterGameMode_LastManStanding")||(g_js&&strstr(Nm(Cls(gm)),"Menu")))&&(int)(now-g_jt)>6000){ g_js++; g_jt=now+24000; { static wchar_t to[200]; wsprintfW(to,g_name[0]?L"%s?RHName=%s":L"%s",g_join,g_name); RH_Join(to); } }
    U gs=At<U>(w,0x58); if(g_js&&!gm&&gs&&At<BYTE>(gs,0x525)){ U as=At<U>(At<U>(w,0x30),0xa0); int n=At<int>(At<U>(w,0x30),0xa8); for(int i=0;i<n;i++){ U a=At<U>(as,8*(U)i); if(a&&IsA(a,"ShooterPlayerController")&&At<U>(a,0x3a0)) { U me=At<U>(a,0x3a0); Release(me,"guest"); At<BYTE>(me,0x145d)=0; } } }
    if(now-l>5000){ l=now; Log("guest: world=%s net=%d hostSide=%d stage=%d actors=%d",Nm(w),d!=0,gm!=0,g_js,At<int>(At<U>(w,0x30),0xa8)); } }
struct Swap{ U ch; int idx; DWORD at; int n; }; static Swap g_sw[32]; static int g_nsw; // tell a remote player's game to raise the gun it was just given
static void Swaps(U*chs,int nc,DWORD now){ for(auto&q:g_sw) if(q.ch&&(int)(now-q.at)>=0){ bool ok=false; for(int i=0;i<nc;i++) ok|=chs[i]==q.ch; if(ok&&q.idx<At<int>(q.ch,0xbd8)) Call(q.ch,"ClientSwapToDesiredWeapon").Arg("DesiredWeapon",q.idx).Go(); q.at=now+2500; if(++q.n>1||!ok) q.ch=0; } }
// Give bots proper names (kill feed, results card)
struct WStr{ const wchar_t*p; int n,m; };
static void NameBots(U gm,U*chs,int nc){
    static const wchar_t*A[]={L"Rad",L"Neon",L"Turbo",L"Gnarly",L"Cosmic",L"Laser",L"Bodacious",L"Tubular",L"Mullet",L"Synth",L"Arcade",L"Chrome",L"Vapor",L"Funky",L"Denim",L"Hair",L"Mega",L"Roller",L"Disco",L"Pixel"};
    static const wchar_t*Z_[]={L"Rick",L"Tiger",L"Viper",L"Brenda",L"Shark",L"Duke",L"Tina",L"Falcon",L"Chad",L"Raccoon",L"Wolf",L"Stacy",L"Cobra",L"Maverick",L"Debbie",L"Ninja",L"Hornet",L"Vince",L"Panther",L"Kid"};
    int done=0; for(int i=0;i<nc&&done<4;i++){ U c=At<U>(chs[i],0x3d0),ps=At<U>(chs[i],0x3b8); if(!c||!ps||IsA(c,"PlayerController")) continue; static int no=-1; if(no<0) no=Off(Cls(ps),"PlayerName"); if(no<0) return;
        wchar_t*cur=At<wchar_t*>(ps,no); if(cur&&wcsncmp(cur,L"BP_",3)&&wcsncmp(cur,L"Shooter",7)&&*cur) continue;
        wchar_t b[64]; wsprintfW(b,L"%s%s%d",A[rand()%20],Z_[rand()%20],rand()%90+10); WStr s={b,lstrlenW(b)+1,lstrlenW(b)+1}; Call(gm,"ChangeName").Arg("Controller",c).Arg("NewName",s).Arg("bNameChange",false).Go(); done++; } }
// Space / gamepad A: the character no longer listens for "Jump", but still has a dead button called "Ultimate". Turn that one into Jump.
static void JumpDown(U ch){ At<UINT32>(ch,0x4a0)|=2; At<float>(ch,0x4a4)=0; }
static void JumpUp(U ch){ ((void(*)(U))At<U>(At<U>(ch,0),0x758))(ch); }
static void JumpKey(U w){
    static int ult=-2,jmp; if(ult==-2){ ult=NameId("Ultimate"); jmp=NameId("Jump"); Log("jump: button names %d %d",ult,jmp); } if(ult<0||jmp<0) return;
    U lv=At<U>(w,0x30); if(!lv) return; U as=At<U>(lv,0xa0); int n=At<int>(lv,0xa8);
    for(int i=0;i<n;i++){ U pc=At<U>(as,8*(U)i); if(!pc||!IsA(pc,"ShooterPlayerController")||At<BYTE>(pc,0x98)==2) continue; U ch=At<U>(pc,0x3a0); if(!ch||!IsA(ch,"ShooterCharacter")) continue;
        if((At<UINT32>(ch,0x4a0)&2)&&At<float>(ch,0x4a4)>0.2f) At<UINT32>(ch,0x4a0)&=~2u; // one press, one jump
        U ic=At<U>(ch,0x128); if(!ic) continue; U b=At<U>(ic,0x168); int m=At<int>(ic,0x170); if(!b||m<1||m>200) continue;
        for(int k=0;k<m;k++){ U e=b+0xb0*(U)k,d; if(At<int>(e,8)!=ult||!(d=At<U>(e,0x40))) continue; U fn=At<U>(d,0x10)-(U)B; bool up=At<BYTE>(e,0x10)==1;
            if(fn!=(up?0x29fe00u:0x29fde0u)) continue; At<U>(d,0x10)=up?(U)JumpUp:(U)JumpDown; At<int>(e,8)=jmp; if(!up) Log("jump: key ready for %s",Nm(ch)); } } }
// ---------------------------------------------------------------- results screen, names, leaving
struct Txt{ U v[3]; };
static void SetText(U block,const wchar_t*s){ static U lib; if(!lib) lib=FindObj("Default__KismetTextLibrary"); if(!lib) return; WStr f={s,lstrlenW(s)+1,lstrlenW(s)+1};
    Call c(lib,"Conv_StringToText"); c.Arg("InString",f).Go(); int r=c.f?Off(c.f,"ReturnValue"):-1; if(r<0) return; Txt x=*(Txt*)(c.b+r); Call(block,"SetText").Arg("InText",x).Go(); }
static wchar_t g_killer[64]; static U g_me; static bool g_meDead,g_remoteAlive; static int g_total,g_exit;
static void PlayerNameOf(U pawn,wchar_t*out){ out[0]=0; U ps=pawn?At<U>(pawn,0x3b8):0; if(!ps) return; static int no=-1; if(no<0) no=Off(Cls(ps),"PlayerName"); if(no<0) return; wchar_t*n=At<wchar_t*>(ps,no); if(n) lstrcpynW(out,n,60); }
// The two "back to the lobby" buttons led to a loading picture that never ends. A native UFunction handler just has to step over the call and return.
static void Step(U stack){ U&code=At<U>(stack,0x20); code+=code!=0; }
static void ExitClicked(U,U stack,void*){ Step(stack); g_exit=1; }
static void LeaveClicked(U,U stack,void*){ Step(stack); g_exit=2; }
// The host tells each player who got them, as an ordinary chat-style engine message that starts with RHK:
static void TellKiller(U c,U killer){ if(!c||!IsA(c,"PlayerController")) return; wchar_t nm[64]; PlayerNameOf(killer,nm); if(At<BYTE>(c,0x98)!=2){ lstrcpyW(g_killer,nm); return; }
    static wchar_t m[80]; wsprintfW(m,L"RHK:%s",nm); WStr s={m,lstrlenW(m)+1,lstrlenW(m)+1}; Call(c,"ClientMessage").Arg("S",s).Arg("MsgLifeTime",1.0f).Go(); }
typedef void(*NativeFn)(U,U,void*); static NativeFn g_msg;
static void OnMessage(U o,U stack,void*r){ if(!At<U>(stack,0x20)){ WStr s=*(WStr*)At<U>(stack,0x28); if(s.p&&s.n>=5&&!wcsncmp(s.p,L"RHK:",4)){ lstrcpynW(g_killer,s.p+4,60); Log("host says: killed by %S",g_killer); return; } } g_msg(o,stack,r); }
static void HookButtons(){ static bool done; if(done) return; done=true; U a=At<U>((U)B,0x3ca7f20); int c=At<int>((U)B,0x3ca7f2c),n=0; for(int i=0;i<c;i++){ U o=At<U>(a,24*(U)i); if(!o||strcmp(Nm(Cls(o)),"Function")) continue; const char*f=Nm(o),*own=Nm(At<U>(o,0x20));
    if(!strcmp(f,"ExitClicked")&&!strcmp(own,"ShooterEoMWidgetRNR")){ At<U>(o,0xb0)=(U)ExitClicked; n++; } else if(!strcmp(f,"ClientMessage")&&!strcmp(own,"PlayerController")){ g_msg=(NativeFn)At<U>(o,0xb0); At<U>(o,0xb0)=(U)OnMessage; n++; } else if(!strcmp(f,"LeaveMatch")&&!strcmp(own,"ShooterOptionsMenu")){ At<U>(o,0xb0)=(U)LeaveClicked; n++; } } Log("buttons fixed: %d",n); }
static bool Shown(U o){ for(int i=0;o&&i<12;i++){ if(!strcmp(Nm(o),"/Engine/Transient")) return true; o=At<U>(o,0x20); } return false; }
static void Results(bool host){ // fill in what the game left as sample text
    U a=At<U>((U)B,0x3ca7f20); int c=At<int>((U)B,0x3ca7f2c); wchar_t tot[16]; wsprintfW(tot,L"/%d",g_total);
    for(int i=0;i<c;i++){ U o=At<U>(a,24*(U)i); if(!o||(At<UINT32>(a,24*(U)i+8)&0x20000000)) continue; const char*n=Nm(o); int k=!strcmp(n,"KILLCARD_PLAYERNAME")?1:!strcmp(n,"EOM_RANK_NUMPLAYERS")?2:!strcmp(n,"EOM_TEXT_EXIT")?3:0; if(!k||!strstr(Nm(Cls(o)),"Text")||!Shown(o)) continue;
        SetText(o,k==1?(g_killer[0]?g_killer:L"the closing zone"):k==2?tot:!host?L"QUIT GAME":g_remoteAlive?L"FRIEND PLAYING":L"NEXT MATCH"); } }
static void Rename(U w,U pc,WStr s){ Call(At<U>(w,0xf8),"ChangeName").Arg("Controller",pc).Arg("NewName",s).Arg("bNameChange",false).Go(); }
static void GuestNames(U w){ // a friend's chosen name travels in the join request ("?RHName=..."); the server code that handled renames is gone
    U d=At<U>(w,0x38); if(!d) return; int n=At<int>(d,0x88); for(int i=0;i<n;i++){ U cn=At<U>(At<U>(d,0x80),8*(U)i); if(!cn) continue; U pc=At<U>(cn,0x90),ps=pc?At<U>(pc,0x3b8):0; wchar_t*u=At<wchar_t*>(cn,0x1a8); int len=At<int>(cn,0x1b0); if(!ps||!u||len<2||len>2000||u[len-1]) continue;
        wchar_t*q=wcsstr(u,L"?RHName="); if(!q) continue; wchar_t b[24]; int k=0; for(q+=8;k<20&&(iswalnum(*q)||*q==L'_'||*q==L'-');q++) b[k++]=*q; b[k]=0; if(!k) continue;
        static int no=-1; if(no<0) no=Off(Cls(ps),"PlayerName"); wchar_t*cur=no>0?At<wchar_t*>(ps,no):0; if(cur&&!lstrcmpW(cur,b)) continue; WStr s={b,k+1,k+1}; Rename(w,pc,s); Log("friend is called %S",b); } }
static void LocalTick(U w,bool host){
    HookButtons(); U gs=At<U>(w,0x58),lv=At<U>(w,0x30); if(!gs||!lv) return; DWORD now=GetTickCount(); static U lw; static bool shown; static DWORD l,nt; if(w!=lw){ lw=w; g_me=0; g_meDead=shown=false; g_killer[0]=0; g_total=0; g_exit=0; }
    int in=At<int>(gs,0x3d8); if(in>g_total&&in<=200) g_total=in;
    U pc=0,as=At<U>(lv,0xa0); int n=At<int>(lv,0xa8); bool meThere=false; for(int i=0;i<n;i++){ U a=At<U>(as,8*(U)i); if(!a) continue; if(a==g_me) meThere=true; if(!pc&&At<BYTE>(a,0x98)!=2&&IsA(a,"ShooterPlayerController")) pc=a; }
    U ch=pc?At<U>(pc,0x3a0):0; if(ch&&ch!=g_me&&IsA(ch,"ShooterCharacter")&&!Dying(ch)){ g_me=ch; g_meDead=false; meThere=true; }
    if(host&&ch&&At<int>(ch,0x8a8)==3){ static U sc; static int si; static DWORD st; if(sc!=ch||si!=At<int>(ch,0xbd8)||now-st>15000){ if(sc!=ch||si!=At<int>(ch,0xbd8)) st=now-14000; else st=now; sc=ch; si=At<int>(ch,0xbd8); Call(ch,"OnRep_CurrentWeaponSlots").Go(); } } // joined players get this notice from the network, the host has to be told: it unlocks slots 2 and 3 and their keys
    if(g_me&&!g_meDead&&meThere&&Dying(g_me)){ g_meDead=true; Log("you died"); shown=true; }
    if(At<BYTE>(gs,0x534)) shown=true; // match over: the winner sees the same screen
    if(shown&&now-l>700){ l=now; Results(host); }
    U ps=pc?At<U>(pc,0x3b8):0; if(ps&&g_name[0]&&now-nt>3000){ nt=now; wchar_t cur[64]; static int no=-1; if(no<0) no=Off(Cls(ps),"PlayerName"); wchar_t*q=no>0?At<wchar_t*>(ps,no):0; lstrcpynW(cur,q?q:L"",60); if(lstrcmpW(cur,g_name)){ WStr s={g_name,lstrlenW(g_name)+1,lstrlenW(g_name)+1};
        if(host) Rename(w,pc,s); } }
    if(host) GuestNames(w);
    if(g_exit){ int e=g_exit; g_exit=0; Log("exit button %d",e); if(e==2||!host) Console(w,L"quit"); else if(!g_remoteAlive){ g_nt=0; Log("starting the next match (asked for)"); Console(w,L"open /Game/Maps/WorldMap/worldmap"); } }
}
static void Tick(){
    U w=World(); if(!w) return;
    JumpKey(w);
    { bool guest=g_join[0]!=L'-'&&g_join[0]; if(!guest||!At<U>(w,0xf8)) LocalTick(w,!guest); if(World()!=w) return; }
    if(g_join[0]!=L'-'&&g_join[0]){ JoinTick(w); return; } U gm=At<U>(w,0xf8); if(!gm||!IsA(gm,"ShooterGameMode_LastManStanding")) return;
    U gs=At<U>(w,0x58); if(!gs) return;
    if(w!=g_lastWorld){
        g_lastWorld=w; g_since=GetTickCount(); g_ready=FindClass("ShooterState_UpperBody_Ready"); g_gps=FindObj("Default__GameplayStatics"); g_data=FindObj("ShooterGameModeBaseData");
        int total=Cfg(L"TotalPlayers",50), wait=Cfg(L"LobbySeconds",20);
        At<int>(gm,0x4d8)=Cfg(L"PlayersToSkipWait",1); At<float>(gm,0x4d0)=(float)wait; At<float>(gm,0x4dc)=5.f; At<float>(gm,0x4a0)=(float)wait; At<float>(gm,0x4ec)=5.f;
        U ses=At<U>(gm,0x3e8); if(ses) At<int>(ses,0x39c)=total;
        U cv=At<U>((U)B,0x3ca8bd0); if(cv) At<int>(cv,0x80)=Cfg(L"MaxBots",99);
        Scan(); HookRestart(gm); HookEnd(gm); g_endok=false; g_started=0; g_remoteAlive=false; g_late=Cfg(L"LateJoinSeconds",120); g_nd=0; g_kills=g_hits=0; memset(g_f,0,sizeof g_f); g_acc=Cfg(L"BotAccuracy",35); g_won=false; g_ph=-1; g_zsp=Cfg(L"ZoneSpeedPercent",150); if(g_zsp<10) g_zsp=10; srand(GetTickCount()); if(Cfg(L"HostForFriends",1)) RH_Listen(Cfg(L"Port",7777)); Log("match world ready: total=%d lobby=%ds data=%d",total,wait,g_data!=0);
    }
    if(GetTickCount()-g_since<3000||!g_data) return;
    U lvl=At<U>(w,0x30), acts=At<U>(lvl,0xa0); int n=At<int>(lvl,0xa8); static U pcs[128],chs[256]; int np=0,nc=0;
    for(int i=0;i<n;i++){ U a=At<U>(acts,8*(U)i); if(!a||(At<BYTE>(a,0x150)&0)) continue;
        if(IsA(a,"ShooterPlayerController")){ if(np<128) pcs[np++]=a; } else if(IsA(a,"ShooterCharacter")&&nc<256&&At<U>(a,0x3d0)&&At<U>(a,0x178)&&!Dying(a)) chs[nc++]=a; }
    for(int i=0;i<np;i++){ U pc=pcs[i],ps=At<U>(pc,0x3b8); if(!ps||At<U>(pc,0x3a0)) continue; if(At<BYTE>(gs,0x525)){ bool out=!g_started||GetTickCount()-g_started>(DWORD)g_late*1000||g_won; for(int k=0;k<g_nd;k++) out|=g_dead[k]==pc; if(out) continue; }
        static U tried; static DWORD when; if(tried==pc&&GetTickCount()-when<4000) continue; tried=pc; when=GetTickCount();
        Call(pc,"ServerSetChosenClass").Arg("ClassIndex",0).Go(); if(!At<U>(pc,0x3a0)) Call(pc,"ServerRestartPlayer").Go();
        Call(pc,"ServerFullyLoaded").Go(); Log("player spawn: pawn=%s",Nm(At<U>(pc,0x3a0))); }
    int g=0; for(int i=0;i<nc&&g<8;i++){ U ch=chs[i]; if(!At<U>(ch,0x3d0)||At<int>(ch,0xbd8)||!At<U>(ch,0x178)) continue;
        bool bot=!IsA(At<U>(ch,0x3d0),"PlayerController");
        U m=At<U>(g_data,0x5b8); if(m) Give(w,ch,m);
        g++; if(!bot) Log("starting gear given to player %s",Nm(ch)); }
    for(int i=0;i<nc;i++){ U ch=chs[i],sm=At<U>(ch,0x1120); if(!sm||!At<U>(ch,0xc48)||!At<U>(ch,0x3d0)||!g_ready) continue; // bots: finish the spawn animation state
        U st=At<U>(sm,0x100); if(st&&!strcmp(Nm(Cls(st)),"ShooterState_Spawn")&&!IsA(At<U>(ch,0x3d0),"PlayerController")&&At<BYTE>(At<U>(gm,0x3e8)?gs:gs,0x525)&&Landed(ch)) ((void(*)(U,U))(B+0x2914c0))(ch,g_ready); }
    NameBots(gm,chs,nc);
    if(At<BYTE>(gs,0x525)){
        DWORD now=GetTickCount(); if(!g_started) g_started=now; g_remoteAlive=false; for(int i=0;i<np;i++) if(At<BYTE>(pcs[i],0x98)==2&&At<U>(pcs[i],0x3a0)&&!Dying(At<U>(pcs[i],0x3a0))) g_remoteAlive=true; int alive=0; At<float>(gm,0x4cc)=At<float>(gm,0x3e4)=1e9f; // one life
        U cv=At<U>((U)B,0x3ca8bd0); if(cv&&At<int>(cv,0x80)&&nc>1){ At<int>(cv,0x80)=0; At<int>(gm,0x568)=0; Log("match full: %d in, %d real players; bot refill off",nc,np); }
        for(int i=0;i<nc;i++){ U ch=chs[i]; if(At<float>(ch,0x1144)>0) alive++; }
        for(int i=0;i<nc;i++) if(At<float>(chs[i],0x1144)<=0){ if(!alive){ alive=1; At<float>(chs[i],0x1144)=1.f; } else Kill(gm,chs[i]); } // somebody always wins
        if(At<int>(gs,0x8f4)!=alive){ At<int>(gs,0x8f4)=alive; Call(gs,"OnRep_NumAlive").Go(); }
        for(int i=0;i<np;i++) if(At<BYTE>(pcs[i],0x98)==2&&At<U>(pcs[i],0x3a0)) Release(At<U>(pcs[i],0x3a0),"friend");
        Swaps(chs,nc,now);
        ZonesTick(gs,chs,nc,now);
        static DWORD lh; if(now-lh>30000){ lh=now; Log("alive=%d hits=%d deaths=%d",alive,g_hits,g_kills); }
        if(!g_won&&alive==1&&g_kills>0){ g_won=true; g_wt=now; for(int i=0;i<nc;i++) if(!Dying(chs[i])) Log("WINNER: %s (%s)",Nm(chs[i]),IsA(At<U>(chs[i],0x3d0),"PlayerController")?"PLAYER":"bot"); }
        if(g_won&&!g_endok&&now-g_wt>3000){ g_endok=true; g_nt=now; EndGate(gm); }
        { static int nx=-1; if(nx<0) nx=Cfg(L"NextMatchSeconds",25); if(g_endok&&g_nt&&nx>0&&now-g_nt>(DWORD)nx*1000){ g_nt=0; Log("starting the next match"); Console(w,L"open /Game/Maps/WorldMap/worldmap"); return; } }
        for(int i=0;i<nc;i++){ U ch=chs[i],c=At<U>(ch,0x3d0); if(Dying(ch)||!At<U>(ch,0xc48)) continue; bool bot=IsA(c,"ShooterBotAIController"); Fight(ch,chs,nc,bot,now); if(!bot){ Shoot(ch,chs,nc,now); if(At<int>(ch,0x8a8)<3) At<int>(ch,0x8a8)=3; } // three gun slots, no padlocks
            At<BYTE>(ch,0x145d)=0; // weapons were locked for the drop
            bool rl=bot&&strstr(Nm(Cls(At<U>(At<U>(ch,0x1120),0x100))),"Reload"); // bots also top up half-full guns; the server used to finish that
            if(bot&&At<int>(At<U>(ch,0xc48),0x450)>0&&(rl||At<int>(At<U>(ch,0xc48),0xb2c)<=0)){ Fighter&f=Fi(ch); if(!f.reload) f.reload=now; else if(now-f.reload>2500){ Load(ch,At<U>(ch,0xc48),0); f.reload=0; if(rl&&g_ready) ((void(*)(U,U))(B+0x2914c0))(ch,g_ready); } } else if(bot) Fi(ch).reload=0; if(!Landed(ch)) continue;
            float*l=Loc(ch); // standing on a loot spot: take a gun (the client build has no code left that hands out loot)
            if(At<int>(ch,0xbd8)<(bot?2:4)) for(int j=0;j<g_nl;j++){ Spot&s=g_loot[j]; if(s.used&&now-s.used<60000) continue; if(!Live(s)) continue; float*q=Loc(s.o);
                if(D2(l,q)<250.f*250.f&&fabsf(l[2]-q[2])<250){ s.used=now; U g=g_ng?Give(w,ch,NewGun(ch)):0; if(g) Load(ch,g,bot?400:90); ((void(*)(U,int))(B+0x2a7da0))(ch,At<int>(ch,0xbd8)-1); if(!bot&&At<BYTE>(c,0x98)==2){ Swap&q=g_sw[g_nsw++&31]; q.ch=ch; q.idx=At<int>(ch,0xbd8)-1; q.at=now+1500; q.n=0; }
                    static int c2; if(!bot||c2++<10) Log("%s looted %s",bot?"bot":"PLAYER",Nm(g)); break; } }
            if(!bot||(now/250+i)%4) continue; U m=Mind(c); if(!m||(strcmp(Nm(Cls(m)),"ShooterAIState_Patrolling")&&strcmp(Nm(Cls(m)),"ShooterAIState_FleeToSafeZone"))) continue;
            { U mv=At<U>(ch,0x400); float vx=At<float>(mv,0x114),vy=At<float>(mv,0x118); if(vx*vx+vy*vy>50.f*50.f) continue; } // already on the way somewhere
            Spot*best[6]={}; float bd[6]; int nb=0; // the six nearest spots we are not already standing on
            for(int j=0;j<g_nl;j++){ Spot&s=g_loot[j]; if(!Live(s)) continue; float d=D2(l,Loc(s.o)); if(d<600.f*600.f||(nb==6&&d>=bd[5])) continue; int zi=ZoneAt(gs,Loc(s.o)); if(zi>=0&&Z(gs,zi)) continue;
                int k=nb<6?nb++:(d<bd[5]?5:-1); if(k<0) continue; while(k>0&&bd[k-1]>d){ bd[k]=bd[k-1]; best[k]=best[k-1]; k--; } bd[k]=d; best[k]=&s; }
            if(nb) ((void(*)(U,U))(B+0x225e80))(c,best[rand()%nb]->o); }
    }
    static int lp=-1,lc=-1; if(np!=lp||nc!=lc){ lp=np; lc=nc; Log("players=%d characters=%d",np,nc); }
}
static LONG Ef(EXCEPTION_POINTERS*e){ Log("EXCEPTION %x at rva %x",e->ExceptionRecord->ExceptionCode,(DWORD)((U)e->ExceptionRecord->ExceptionAddress-(U)B)); return EXCEPTION_EXECUTE_HANDLER; }
static void CALLBACK TimerCb(HWND,UINT,UINT_PTR,DWORD){ static bool busy; if(busy) return; busy=true; __try{ Tick(); }__except(Ef(GetExceptionInformation())){} busy=false; }
void OnReady(HWND h){ PostMessageW(h,RHMSG+1,0,(LPARAM)TimerCb); }
static int AllowLateJoin(){ BYTE*p=B+0x25089b; if(p[0]!=0x0f||p[1]!=0x85) return 0; DWORD o; VirtualProtect(p,2,PAGE_EXECUTE_READWRITE,&o); p[0]=0x90; p[1]=0xe9; VirtualProtect(p,2,o,&o); return 1; } // the match kicked anyone who arrived after the drop
extern "C" __declspec(dllexport) int g_patched=0;
struct Boot{ Boot(){
    B=(BYTE*)GetModuleHandleW(0); if(!Near()) return;
    static const UINT32 L[]={0x425aa0,0x426720,0x426400};
    for(UINT32 r:L) g_patched+=SkipOnHost(r);
    g_patched+=RestoreServerMovement(); g_patched+=FixNetMode(); g_patched+=FixIsLocal(); g_patched+=RestoreJump(); g_patched+=AllowLateJoin();
    HMODULE me; GetModuleHandleExW(6,(LPCWSTR)&g_patched,&me); GetModuleFileNameW(me,g_dir,MAX_PATH); wchar_t*e=g_dir; for(wchar_t*q=g_dir;*q;q++) if(*q==L'\\') e=q+1; *e=0;
    { wchar_t p[MAX_PATH]; lstrcpyW(p,g_dir); lstrcatW(p,L"rhhost.ini"); GetPrivateProfileStringW(L"Host",L"JoinAddress",L"-",g_join,120,p); GetPrivateProfileStringW(L"Host",L"PlayerName",L"",g_name,21,p); int k=0; for(wchar_t*q=g_name;*q;q++) if(iswalnum(*q)||*q==L'_'||*q==L'-') g_name[k++]=*q; g_name[k]=0; } // decide host or guest right now
    AddVectoredExceptionHandler(1,Veh); Log("---- Radical Heights Host 1.0.0 loaded, patches=%d",g_patched);
} } g_boot;
