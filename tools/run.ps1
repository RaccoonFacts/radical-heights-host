param([string]$Url,[string]$Extra='-game -log',[int]$Wait=45,[string]$Tag='t')
$r='C:\Program Files (x86)\Steam\steamapps\common\RNR\ShooterGame'
Get-Process RadicalHeights,BossFault,BKPFrontEnd -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep 2; $t0=Get-Date
$a=@(); if($Url){$a+='"'+$Url+'"'}; $a+=$Extra
Start-Process "$r\Binaries\Win64\RadicalHeights.exe" -ArgumentList ($a -join ' ') -WorkingDirectory "$r\Binaries\Win64"
Start-Sleep $Wait
& "$PSScriptRoot\shot.ps1" -Out "$PSScriptRoot\$Tag"
Get-ChildItem "$r\Saved\Logs\*" -Include ShooterGame*.log,cef3*.log,BossReport*.txt | Where-Object LastWriteTime -gt $t0 | ForEach-Object { "#### $($_.Name)"; $fs=[IO.File]::Open($_.FullName,'Open','Read','ReadWrite'); $x=(New-Object IO.StreamReader $fs).ReadToEnd(); $fs.Close(); ($x -split "`n") | Where-Object {$_ -notmatch 'ShaderResource|CollisionProfile|LogD3D11|LogMemory|LogStreaming|FLandscape'} | ForEach-Object { if($_.Length -gt 300){$_.Substring(0,300)}else{$_} } | Select-Object -Last 70 }
