param([string]$Out,[string]$Proc='RadicalHeights')
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Runtime.InteropServices;
public static class W{[StructLayout(LayoutKind.Sequential)]public struct R{public int L,T,Rt,B;}
[DllImport("user32.dll")]public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);
[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr d,uint f);}
"@
[void][W]::SetProcessDPIAware()
foreach($p in Get-Process $Proc -ErrorAction SilentlyContinue){
 $h=$p.MainWindowHandle; if($h -eq 0){"pid $($p.Id) no window";continue}
 $r=New-Object W+R; [void][W]::GetWindowRect($h,[ref]$r); $w=$r.Rt-$r.L;$t=$r.B-$r.T
 "pid $($p.Id) '$($p.MainWindowTitle)' $w x $t responding=$($p.Responding) memMB=$([int]($p.WorkingSet64/1MB))"
 if($w -lt 50){continue}
 $b=New-Object Drawing.Bitmap $w,$t; $g=[Drawing.Graphics]::FromImage($b); $d=$g.GetHdc(); [void][W]::PrintWindow($h,$d,2); $g.ReleaseHdc($d)
 $s=New-Object Drawing.Bitmap $b,1280,([int](1280*$t/$w)); $s.Save("$Out.png"); $g.Dispose()
}
