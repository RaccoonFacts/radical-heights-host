// Runs requested calls on the game thread (window messages are pumped there).
#include <windows.h>
struct Req{ UINT64 fn,a,b,c,d,ret,done,code; };
static WNDPROC g_old; static HWND g_w;
static const UINT RHMSG=WM_APP+0x5A1;
static void Run(Req*r){
    __try{ r->ret=((UINT64(*)(UINT64,UINT64,UINT64,UINT64))r->fn)(r->a,r->b,r->c,r->d); r->code=0; }
    __except(r->code=GetExceptionCode(),EXCEPTION_EXECUTE_HANDLER){}
    r->done=1;
}
static LRESULT CALLBACK Proc(HWND h,UINT m,WPARAM w,LPARAM l){
    if(m==RHMSG+1){ SetTimer(h,0x5A1,250,(TIMERPROC)l); return 0; } //TIMERARM
    if(m==RHMSG){ Run((Req*)l); return 0; }
    return CallWindowProcW(g_old,h,m,w,l);
}
static BOOL CALLBACK En(HWND h,LPARAM){
    DWORD p; wchar_t c[64]={}; GetWindowThreadProcessId(h,&p); GetClassNameW(h,c,64);
    if(p==GetCurrentProcessId()&&!lstrcmpW(c,L"UnrealWindow")&&IsWindowVisible(h)){ g_w=h; return FALSE; }
    return TRUE;
}
static DWORD WINAPI Init(void*){
    while(!g_w){ EnumWindows(En,0); if(!g_w) Sleep(200); }
    g_old=(WNDPROC)SetWindowLongPtrW(g_w,GWLP_WNDPROC,(LONG_PTR)Proc);
    extern void OnReady(HWND); OnReady(g_w); return 0;
}
BOOL WINAPI DllMain(HINSTANCE h,DWORD r,void*){
    if(r==DLL_PROCESS_ATTACH){ DisableThreadLibraryCalls(h); CloseHandle(CreateThread(0,0,Init,0,0,0)); }
    return TRUE;
}
