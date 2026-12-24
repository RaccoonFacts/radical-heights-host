from go import *
import ctypes as C, os
k32=C.windll.kernel32; ps=C.windll.psapi
def export(s,name,dll='mod/core.dll'):
    k32.LoadLibraryExW.restype=C.c_void_p; k32.GetProcAddress.restype=C.c_void_p; k32.GetProcAddress.argtypes=[C.c_void_p,C.c_char_p]
    m=k32.LoadLibraryExW(os.path.abspath(dll),None,1); off=k32.GetProcAddress(m,name.encode())-m
    arr=(C.c_void_p*1024)(); n=C.c_ulong(); ps.EnumProcessModules.argtypes=[C.c_void_p,C.c_void_p,C.c_ulong,C.c_void_p]; ps.GetModuleFileNameExW.argtypes=[C.c_void_p,C.c_void_p,C.c_wchar_p,C.c_ulong]
    ps.EnumProcessModules(s.h,arr,C.sizeof(arr),C.byref(n)); b=C.create_unicode_buffer(400)
    for i in range(n.value//8):
        ps.GetModuleFileNameExW(s.h,arr[i],b,400)
        if os.path.basename(b.value).lower()==os.path.basename(dll).lower(): return arr[i]+off
