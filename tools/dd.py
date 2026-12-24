import ctypes as C, capstone, os,sys
k=C.windll.kernel32; k.LoadLibraryExW.restype=C.c_void_p; k.GetProcAddress.restype=C.c_void_p; k.GetProcAddress.argtypes=[C.c_void_p,C.c_char_p]
m=k.LoadLibraryExW(os.path.abspath('mod/core.dll'),None,1); a=k.GetProcAddress(m,sys.argv[1].encode()); 
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64).disasm(C.string_at(a,0xd0),0): print(hex(i.address),i.mnemonic,i.op_str)
