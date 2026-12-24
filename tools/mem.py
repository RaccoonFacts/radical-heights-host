import ctypes as C, struct, subprocess, collections, sys, re
from ctypes import wintypes as W
k=C.WinDLL('kernel32',use_last_error=True); ps=C.WinDLL('psapi')
k.OpenProcess.restype=W.HANDLE; k.ReadProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.c_void_p]
k.WriteProcessMemory.argtypes=k.ReadProcessMemory.argtypes
ps.EnumProcessModules.argtypes=[W.HANDLE,C.c_void_p,W.DWORD,C.c_void_p]
class G:
    def __init__(s,pid=None):
        if not pid:
            o=subprocess.run(['tasklist','/FI','IMAGENAME eq RadicalHeights.exe','/FO','CSV','/NH'],capture_output=True,text=True).stdout
            pid=int(o.split('"')[3])
        s.pid=pid; s.h=k.OpenProcess(0x1F0FFF if False else 0x0438,False,pid)
        if not s.h: raise OSError(C.get_last_error())
        m=(C.c_void_p*4)(); n=W.DWORD(); ps.EnumProcessModules(s.h,m,32,C.byref(n)); s.base=m[0]; s.nc={}
    def r(s,a,n):
        b=C.create_string_buffer(n)
        return b.raw if a and k.ReadProcessMemory(s.h,a,b,n,None) else b'\0'*n
    def q(s,a): return struct.unpack('<Q',s.r(a,8))[0]
    def i(s,a): return struct.unpack('<i',s.r(a,4))[0]
    def f(s,a): return struct.unpack('<f',s.r(a,4))[0]
    def names(s):
        return s.q(s.base+NAMES)
    def nm(s,idx):
        if idx in s.nc: return s.nc[idx]
        e=s.q(s.q(s.names()+8*(idx>>14))+8*(idx&0x3fff)); b=s.r(e,1040)
        t=b[16:].split(b'\0\0')[0] if b[0]&1 else b[16:].split(b'\0')[0]
        t=t.decode('utf-16le' if b[0]&1 else 'latin1','replace'); s.nc[idx]=t; return t
    def name(s,o):
        a,b=struct.unpack('<ii',s.r(o+0x18,8)); t=s.nm(a); return t+('_%d'%(b-1) if b else '')
    def cls(s,o): return s.name(s.q(o+0x10))
    def fstr(s,a):
        p,n=struct.unpack('<Qi',s.r(a,12)); return s.r(p,n*2)[:-2].decode('utf-16le','replace') if 0<n<4000 else ''
    def objs(s):
        a=s.q(s.base+0x3ca7f20); n=0
        while True:
            b=s.r(a+n*24,24*4096)
            if not any(b): break
            for j in range(4096):
                p=struct.unpack_from('<Q',b,24*j)[0]
                if p: yield p
            n+=4096
            if n>1200000: break
    def supers(s,c):
        o=[]
        while c and len(o)<20: o.append(s.name(c)); c=s.q(c+0x30)
        return o
    def path(s,o):
        p=[]
        while o and len(p)<8: p.append(s.name(o)); o=s.q(o+0x20)
        return '.'.join(reversed(p))
NAMES=0x3c9f658
