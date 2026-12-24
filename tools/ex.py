from two import *
import ctypes
U=ctypes.windll.user32; U.SetForegroundWindow.argtypes=[W.HWND]
s=Two(pids()[0]); h=s.wnd(); U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(h); U.keybd_event(0x12,0,2,0); time.sleep(.5); r=W.RECT(); U.GetWindowRect(h,C.byref(r)); w=r.right-r.left; hh=r.bottom-r.top
U.SetCursorPos(r.left+int(w*1010/1280),r.top+int(hh*517/554)); time.sleep(.3); U.mouse_event(2,0,0,0,0); time.sleep(.1); U.mouse_event(4,0,0,0,0)
