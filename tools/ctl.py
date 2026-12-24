from props import *
k.VirtualAllocEx.restype=C.c_void_p; k.VirtualAllocEx.argtypes=[W.HANDLE,C.c_void_p,C.c_size_t,W.DWORD,W.DWORD]
k.CreateRemoteThread.restype=W.HANDLE; k.CreateRemoteThread.argtypes=[W.HANDLE,C.c_void_p,C.c_size_t,C.c_void_p,C.c_void_p,W.DWORD,C.c_void_p]
k.GetModuleHandleW.restype=C.c_void_p; k.GetProcAddress.restype=C.c_void_p; k.GetProcAddress.argtypes=[C.c_void_p,C.c_char_p]
k.WaitForSingleObject.argtypes=[W.HANDLE,W.DWORD]
u=C.WinDLL('user32'); u.PostMessageW.argtypes=[W.HWND,C.c_uint,C.c_size_t,C.c_size_t]
import time,os
class Ctl(G):
    def __init__(s):
        super().__init__()
        s.h=k.OpenProcess(0x0438|0x0002|0x0008|0x0020,False,s.pid); s.idx=None; s.hw=None
    def w(s,a,b):
        if not k.WriteProcessMemory(s.h,a,bytes(b),len(b),None): raise OSError(C.get_last_error())
    def alloc(s,n): return k.VirtualAllocEx(s.h,None,n,0x3000,4)
    def mem(s,b): a=s.alloc(len(b)+16); s.w(a,b); return a
    def fs(s,t): b=(t+'\0').encode('utf-16le'); return struct.pack('<Qii',s.mem(b),len(t)+1,len(t)+1)
    def inject(s,path):
        a=s.mem((os.path.abspath(path)+'\0').encode('utf-16le'))
        t=k.CreateRemoteThread(s.h,None,0,k.GetProcAddress(k.GetModuleHandleW('kernel32.dll'),b'LoadLibraryW'),a,0,None)
        k.WaitForSingleObject(t,10000); time.sleep(1)
    def wnd(s):
        if s.hw: return s.hw
        r=[]
        @C.WINFUNCTYPE(C.c_bool,W.HWND,C.c_void_p)
        def cb(h,_):
            p=W.DWORD(); u.GetWindowThreadProcessId(h,C.byref(p)); b=C.create_unicode_buffer(64); u.GetClassNameW(h,b,64)
            if p.value==s.pid and b.value=='UnrealWindow' and u.IsWindowVisible(h): r.append(h)
            return True
        u.EnumWindows(cb,None); s.hw=r[0]; return s.hw
    def native(s,fn,a=0,b=0,c=0,d=0,to=60):
        r=s.mem(struct.pack('<8Q',fn,a,b,c,d,0,0,0)); u.PostMessageW(s.wnd(),0x8000+0x5A1,0,r)
        t=time.time()
        while time.time()-t<to:
            if s.q(r+48):
                e=s.q(r+56)
                if e: print('  !! exception',hex(e))
                return s.q(r+40)
            time.sleep(.02)
        print('  !! timeout'); return None
    def index(s,fresh=False):
        if s.idx is None or fresh:
            s.idx=collections.defaultdict(list)
            for o in s.objs(): s.idx[s.name(s.q(o+0x10))].append(o)
        return s.idx
    def one(s,cls): 
        l=[o for o in s.index()[cls] if not s.name(o).startswith('Default__')]; return l[-1] if l else None
    def cdo(s,cls): return next(o for o in s.index()[cls] if s.name(o).startswith('Default__'))
    def func(s,o,n):
        c=s.q(o+0x10)
        while c:
            p=s.q(c+0x38)
            while p:
                if s.name(p)==n and s.cls(p)=='Function': return p
                p=s.q(p+0x28)
            c=s.q(c+0x30)
        raise KeyError(n)
    def call(s,o,n,*a):
        f=s.func(o,n); buf=bytearray(1024); p=s.q(f+0x38); i=0; ret=None
        while p:
            off=s.i(p+0x50); t=s.cls(p); nm=s.name(p)
            if nm=='ReturnValue': ret=(off,t)
            elif i<len(a):
                v=a[i]; i+=1
                if t=='StrProperty': b=s.fs(v)
                elif t=='FloatProperty': b=struct.pack('<f',v)
                elif t in('BoolProperty','ByteProperty'): b=bytes([int(v)])
                elif t in('IntProperty',): b=struct.pack('<i',v)
                elif isinstance(v,bytes): b=v
                else: b=struct.pack('<Q',v or 0)
                buf[off:off+len(b)]=b
            p=s.q(p+0x28)
        pa=s.mem(buf); s.native(s.q(s.q(o)+0x1c8),o,f,pa)
        if ret: 
            off,t=ret; return s.q(pa+off) if 'Object' in t or 'Class' in t else s.r(pa+off,1)[0] if t in('BoolProperty','ByteProperty') else s.i(pa+off)
    def prop(s,o,n):
        for own,nm,t,p in fields(s,s.q(o+0x10)):
            if nm==n: return t,p
        raise KeyError(n)
    def get(s,o,n): t,p=s.prop(o,n); return val(s,o,t,p)
    def set(s,o,n,v):
        t,p=s.prop(o,n); a=o+s.i(p+0x50)
        if t=='BoolProperty':
            fs=s.r(p+0x78,4); b=s.r(a+fs[1],1)[0]; b=(b&~fs[2])|(fs[2] if v else 0); s.w(a+fs[1],bytes([b])); return
        s.w(a,struct.pack('<f',v) if t=='FloatProperty' else struct.pack('<Q',v) if 'Object' in t or 'Class' in t else bytes([v]) if t=='ByteProperty' else struct.pack('<i',v))
    def con(s,cmd): s.call(s.cdo('KismetSystemLibrary'),'ExecuteConsoleCommand',s.one('ShooterPlayerController'),cmd,s.one('ShooterPlayerController'))
