// Hosting: opens a real listen port and replaces the server's stripped "send the world to clients" loop.
static U g_drv; static int g_port=7777; static void(*g_flush)(U,float); static DWORD g_netlog;
static int NameId(const char*n){ U t=At<U>((U)B,0x3c9f658); size_t L=strlen(n);
    int N=At<int>(t,0x400); for(int c=0;c<128&&c*0x4000<N;c++){ U ch=At<U>(t,8*(U)c); if(!ch) break; for(int i=0;i<0x4000&&c*0x4000+i<N;i++){ U e=At<U>(ch,8*(U)i); if(e&&!(At<BYTE>(e,0)&1)&&!memcmp((char*)(e+16),n,L+1)) return c*0x4000+i; } } return -1; }
struct Bit{ int off; BYTE mask; bool operator()(U o){ return off>=0&&(At<BYTE>(o,off)&mask); } };
static Bit FindBit(U cls,const char*n){ for(U c=cls;c;c=At<U>(c,0x30)) for(U p=At<U>(c,0x38);p;p=At<U>(p,0x28)) if(!strcmp(Nm(p),n)) return { At<int>(p,0x50)+At<BYTE>(p,0x79), At<BYTE>(p,0x7b) }; return {-1,0}; }
static Bit b_only,b_always,b_useown; static int o_cull=-1,o_freq=-1;
static U g_rep[8192]; static int g_nrep; static DWORD g_repT;
static void ListReplicated(U w){ g_nrep=0; U ls=At<U>(w,0x110); int nl=At<int>(w,0x118);
    for(int l=0;l<nl;l++){ U lv=At<U>(ls,8*(U)l); if(!lv) continue; U as=At<U>(lv,0xa0); int n=At<int>(lv,0xa8);
        for(int i=0;i<n&&g_nrep<8192;i++){ U a=At<U>(as,8*(U)i); if(!a||(!At<BYTE>(a,0x98)&&!(At<BYTE>(a,0x8c)&0x40))) continue;
            if(At<BYTE>(a,0x121)==4&&((bool(*)(U))(B+0x11d3ae0))(a)) continue; g_rep[g_nrep++]=a; } } }
static bool Pending(U o){ return At<UINT32>(At<U>((U)B,0x3ca7f20),24*(U)At<int>(o,0xc)+8)&0x20000000; }
struct Slot{ U actor,ch; DWORD next; }; 
struct Peer{ U conn; Slot s[16384]; }; static Peer* g_peer[16];
static Peer& PeerOf(U c){ int fr=-1; for(int i=0;i<16;i++){ if(g_peer[i]&&g_peer[i]->conn==c) return *g_peer[i]; if(fr<0&&!g_peer[i]) fr=i; }
    if(fr<0) fr=0; if(!g_peer[fr]) g_peer[fr]=(Peer*)VirtualAlloc(0,sizeof(Peer),MEM_COMMIT|MEM_RESERVE,PAGE_READWRITE); memset(g_peer[fr],0,sizeof(Peer)); g_peer[fr]->conn=c; Log("net: new peer connection"); return *g_peer[fr]; }
static Slot& SlotOf(Peer&p,U a){ UINT32 h=(UINT32)(a>>4)*2654435761u>>18; for(int k=0;k<16384;k++){ Slot&s=p.s[(h+k)&16383]; if(s.actor==a) return s; if(!s.actor){ s.actor=a; return s; } } return p.s[0]; }
static bool Owned(U a,U pc,U pawn){ for(int i=0;a&&i<8;i++){ if(a==pc||a==pawn) return true; a=At<U>(a,0xa0); } return false; }
static int g_sent,g_opened;
static void Replicate(U drv,float dt){
    U w=At<U>(drv,0xa8); int nc=At<int>(drv,0x88); if(!w||!nc) return; DWORD now=GetTickCount(); At<int>(drv,0x290)++; // ReplicationFrame: without it nothing is re-compared
    if(now-g_repT>200){ g_repT=now; ListReplicated(w); }
    if(o_cull<0){ U c=FindClass("Actor"); b_only=FindBit(c,"bOnlyRelevantToOwner"); b_always=FindBit(c,"bAlwaysRelevant"); b_useown=FindBit(c,"bNetUseOwnerRelevancy"); o_cull=Off(c,"NetCullDistanceSquared"); o_freq=Off(c,"NetUpdateFrequency"); }
    static U pre[8192]; int np=0; (void)np;
    static bool done[8192]; memset(done,0,g_nrep);
    for(int k=0;k<nc;k++){ U cn=At<U>(At<U>(drv,0x80),8*(U)k); if(!cn||At<int>(cn,0x134)!=3) continue;
        U pc=At<U>(cn,0x90); if(!pc||Pending(pc)) continue; U pawn=At<U>(pc,0x3a0); 
        { U mv=pawn?At<U>(pawn,0x400):0; if(mv&&IsA(mv,"ShooterCharacterMovement")) At<float>(mv,0xbb64)=0.25f; } // time budget for this player's moves; the server code that refilled it was stripped
        Call vt(pc,"GetViewTarget"); U view=vt.Go(); if(!view) view=pawn?pawn:pc; At<U>(cn,0x88)=view;
        Peer&p=PeerOf(cn); float*vl=At<U>(view,0x178)?Loc(view):0;
        // refresh actor -> channel map from the live channel list
        for(auto&s:p.s) s.ch=0; U oc=At<U>(cn,0x68); int on=At<int>(cn,0x70);
        for(int i=0;i<on;i++){ U ch=At<U>(oc,8*(U)i); if(ch&&IsA(ch,"ActorChannel")&&At<U>(ch,0x68)) SlotOf(p,At<U>(ch,0x68)).ch=ch; }
        int budget=60;
        for(int pass=0;pass<2;pass++) for(int i=0;i<g_nrep;i++){ U a=g_rep[i]; if(!a) continue; bool first=a==pc||a==pawn||a==At<U>(w,0x58)||a==At<U>(pc,0x3b8); if(first!=(pass==0)) continue;
            if(Pending(a)){ g_rep[i]=0; continue; }
            Slot&s=SlotOf(p,a); if((int)(now-s.next)<0) continue;
            bool own=Owned(a,pc,pawn); if(b_only(a)&&!own) continue;
            bool rel=own||b_always(a); if(!rel&&vl&&At<U>(a,0x178)){ float*l=Loc(a),z=l[2]-vl[2]; rel=D2(l,vl)+z*z<At<float>(a,o_cull); }
            if(!rel&&b_useown(a)&&At<U>(a,0xa0)){ U o=At<U>(a,0xa0); if(At<U>(o,0x178)&&vl) rel=D2(Loc(o),vl)<At<float>(o,o_cull); }
            if(!rel){ if(s.ch){ ((void(*)(U))At<U>(At<U>(s.ch,0),0x210))(s.ch); s.ch=0; } s.next=now+500; continue; }
            if(!((bool(*)(U,int))At<U>(At<U>(cn,0),0x260))(cn,0)) break; // link is full, continue next frame
            if(!s.ch){ if(budget<=0) continue; if(!((bool(*)(U,U))At<U>(At<U>(cn,0),0x2c0))(cn,a)){ s.next=now+500; continue; }
                budget--; U ch=((U(*)(U,int,bool,int))(B+0x14ddaf0))(cn,2,true,-1); if(!ch) break; ((void(*)(U,U))(B+0x139e880))(ch,a); s.ch=ch; g_opened++; }
            if(At<BYTE>(s.ch,0x30)&2) continue; // closing
            if(!done[i]){ done[i]=true; ((void(*)(U,U))(B+0x11c2280))(a,drv); }
            if(((U(*)(U))(B+0x1399f50))(s.ch)&0xff) g_sent++;
            float f=At<float>(a,o_freq); if(f<1) f=1; if(f>30) f=30; s.next=now+(DWORD)(1000/f); } }
}
static LONG NEf(EXCEPTION_POINTERS*e){ static int n; if(n++<20) Log("NET EXCEPTION %x at rva %x addr %x",e->ExceptionRecord->ExceptionCode,(DWORD)((U)e->ExceptionRecord->ExceptionAddress-(U)B),(DWORD)e->ExceptionRecord->ExceptionInformation[1]); return EXCEPTION_EXECUTE_HANDLER; }
static void FlushHook(U drv,float dt){
    if(drv==g_drv){ __try{ Replicate(drv,dt); }__except(NEf(GetExceptionInformation())){}
        DWORD now=GetTickCount(); if(now-g_netlog>5000&&At<int>(drv,0x88)){ g_netlog=now; U c=At<U>(At<U>(drv,0x80),0); Log("net: clients=%d state=%d pc=%s replicated=%d opened=%d sent=%d channels=%d",At<int>(drv,0x88),At<int>(c,0x134),Nm(At<U>(c,0x90)),g_nrep,g_opened,g_sent,At<int>(c,0x70)); } }
    g_flush(drv,dt);
}
static LONG CALLBACK Veh(EXCEPTION_POINTERS*e){ static int n; DWORD c=e->ExceptionRecord->ExceptionCode; if((c==0xC0000005||c==0xC0000409||c==0xC00000FD||c==0x80000003||c==0xC000001D)&&n<12){ n++; U*sp=(U*)e->ContextRecord->Rsp; char b[400]; int k=wsprintfA(b,"CRASHPOINT %x rva %x data %x stack:",c,(DWORD)((U)e->ExceptionRecord->ExceptionAddress-(U)B),(DWORD)e->ExceptionRecord->ExceptionInformation[1]);
    for(int i=0,m=0;i<300&&m<14;i++){ if(IsBadReadPtr(sp+i,8)) break; U v=sp[i]-(U)B; if(v>0x1000&&v<0x2c20000){ k+=wsprintfA(b+k," %x",(DWORD)v); m++; } } Log("%s",b); HMODULE m=0; wchar_t f[260]=L""; GetModuleHandleExW(6,(LPCWSTR)e->ExceptionRecord->ExceptionAddress,&m); GetModuleFileNameW(m,f,260); Log("   in %S +%x rcx=%x rdx=%x tid=%d",f,(DWORD)((U)e->ExceptionRecord->ExceptionAddress-(U)m),(DWORD)e->ContextRecord->Rcx,(DWORD)e->ContextRecord->Rdx,GetCurrentThreadId()); } return EXCEPTION_CONTINUE_SEARCH; }
static UINT64 g_win; static U WinSockets(U){ U n=g_win; return ((U(*)(U*))(B+0xa5d620))(&n); }
static void Slot8(U at,void*f){ DWORD o; VirtualProtect((void*)at,8,PAGE_READWRITE,&o); *(U*)at=(U)f; VirtualProtect((void*)at,8,o,&o); }
static bool PlainIP(){ if(!g_win){ int id=NameId("WINDOWS"); U c=FindObj("Default__IpNetDriver"); if(id<0||!c){ Log("net: no windows sockets %d",id); return false; } g_win=(UINT32)id; Slot8(At<U>(c,0)+0x2d8,WinSockets); }
     U eng=At<U>((U)B,0x3da9bf8); int o=eng?Off(Cls(eng),"NetDriverDefinitions"):-1; if(o<0) return false; U d=At<U>(eng,o); int n=At<int>(eng,o+8); // {DefName, Driver, Fallback}
    for(int i=0;i<n;i++) if(At<U>(d,24*(U)i+8)!=At<U>(d,24*(U)i+16)){ At<U>(d,24*(U)i+8)=At<U>(d,24*(U)i+16); Log("net: driver %d switched to plain internet",i); } return true; }
// Library functions marked "authority only" are swallowed because the client build thinks any networked world is a client. We are the authority.
static void AllowHostFunctions(){ U a=At<U>((U)B,0x3ca7f20); int c=At<int>((U)B,0x3ca7f2c),n=0; for(int i=0;i<c;i++){ U o=At<U>(a,24*(U)i); if(!o||strcmp(Nm(Cls(o)),"Function")||!(At<UINT32>(o,0x88)&4)) continue;
    for(U k=At<U>(o,0x20);k;k=At<U>(k,0x30)) if(!strcmp(Nm(k),"BlueprintFunctionLibrary")){ At<UINT32>(o,0x88)&=~4u; n++; break; } } Log("net: %d host-only helpers enabled",n); }
extern "C" __declspec(dllexport) U RH_Listen(U port){
    Log("net: listen requested"); for(auto q:g_peer) if(q) memset(q,0,sizeof(Peer)); U w=World(); if(!w||At<U>(w,0x38)) return 2; U eng=At<U>((U)B,0x3da9bf8); PlainIP(); int id=NameId("GameNetDriver"); if(id<0){ Log("net: no driver name"); return 3; }
    U nm=(U)(UINT32)id; if(!((bool(*)(U,U,U,U))(B+0x16f1e80))(eng,w,nm,nm)){ Log("net: driver not created"); return 4; }
    Log("net: driver made"); U ctx=((U(*)(U,U))(B+0x16f9aa0))(eng,w), l=At<U>(ctx,0x248), d=0; for(int i=0;i<At<int>(ctx,0x250);i++){ U x=At<U>(l,16*(U)i); if(x&&At<U>(x,0xe8)==nm) d=x; }
    if(!d){ Log("net: driver not found"); return 5; }
    Log("net: driver found %s conncls %x",Nm(Cls(d)),(DWORD)At<U>(d,0xd0)); static BYTE url[0x100]; memset(url,0,sizeof url); ((void*(*)(void*,void*,const wchar_t*,int))(B+0x1714320))(url,0,L"/Game/Maps/WorldMap/worldmap?listen",0); *(int*)(url+0x20)=(int)port;
    Log("net: url ok port %d",*(int*)(url+0x20)); ((void(*)(U,U))(B+0x14f0350))(d,w); Log("net: world attached");
    struct{ wchar_t*p; int n,m; } err={}; 
    bool ok=((bool(*)(U,U,void*,bool,void*))At<U>(At<U>(d,0),0x218))(d,w+0x28,url,false,&err);
    Log("net: listen returned %d",ok); if(!ok){ Log("net: listen failed: %S",err.n?err.p:L"?"); return 6; }
    At<U>(w,0x38)=d; g_drv=d; AllowHostFunctions(); U*vt=(U*)(At<U>(d,0)+0x270); if(*vt!=(U)FlushHook){ g_flush=(void(*)(U,float))*vt; DWORD o; VirtualProtect(vt,8,PAGE_READWRITE,&o); *vt=(U)FlushHook; VirtualProtect(vt,8,o,&o); }
    Log("net: hosting on UDP port %d",*(int*)(url+0x20)); return 1;
}

static void Console(U w,const wchar_t*cmd){ struct S{ const wchar_t*p; int n,m; } s={cmd,lstrlenW(cmd)+1,lstrlenW(cmd)+1};
    U ks=FindObj("Default__KismetSystemLibrary"); U pc=0; U lv=At<U>(w,0x30),as=At<U>(lv,0xa0); for(int i=0;i<At<int>(lv,0xa8);i++){ U a=At<U>(as,8*(U)i); if(a&&IsA(a,"PlayerController")&&At<BYTE>(a,0x98)!=2) pc=a; }
    Log("console: %S (as %s)",cmd,Nm(pc)); Call(ks,"ExecuteConsoleCommand").Arg("WorldContextObject",w).Arg("Command",s).Arg("SpecificPlayer",pc).Go(); }
extern "C" __declspec(dllexport) U RH_Join(const wchar_t*addr){ if(!PlainIP()) return 2; static wchar_t cmd[200]; wsprintfW(cmd,L"open %s",addr); Console(World(),cmd); return 1; }
