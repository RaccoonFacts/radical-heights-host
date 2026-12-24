<#
    setup.ps1 - one-time host setup for the RNR offline backend.

    Must run as Administrator. Does three things, all reversible with -Remove:

      1. Installs certs\rnr-ca.pem into LocalMachine\Root
         (so the CEF frontend trusts the server)
      2. Appends the same CA to ShooterGame\Config\Certs\lawbreakers-ca.pem
         (so the game's libcurl/OpenSSL HTTP client trusts it)
      3. Adds 127.0.0.1 entries for every backend hostname to the hosts file

    Run RNRServer once with --certs-only first, to generate the CA.

    Usage:
      powershell -ExecutionPolicy Bypass -File setup.ps1
      powershell -ExecutionPolicy Bypass -File setup.ps1 -Remove
#>

[CmdletBinding()]
param(
    [switch]$Remove
)

$ErrorActionPreference = 'Stop'

# ---------------------------------------------------------------- paths -------

$ScriptDir    = Split-Path -Parent $MyInvocation.MyCommand.Path
$CaPem        = Join-Path $ScriptDir 'certs\rnr-ca.pem'
$GameRoot     = Split-Path -Parent $ScriptDir
$GameCaBundle = Join-Path $GameRoot 'ShooterGame\Config\Certs\lawbreakers-ca.pem'
$HostsFile    = Join-Path $env:SystemRoot 'System32\drivers\etc\hosts'

$BeginMarker  = '# === RNR OFFLINE BEGIN ==='
$EndMarker    = '# === RNR OFFLINE END ==='
$CaSubject    = 'CN=RNR Local Root CA'

# ------------------------------------------------------------ admin check -----

$identity  = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object Security.Principal.WindowsPrincipal($identity)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host 'This script must run as Administrator.' -ForegroundColor Red
    Write-Host 'Right-click PowerShell -> Run as administrator, then:' -ForegroundColor Yellow
    Write-Host "  powershell -ExecutionPolicy Bypass -File `"$($MyInvocation.MyCommand.Path)`"" -ForegroundColor Yellow
    exit 1
}

# ------------------------------------------------------------- host list ------

$Services = @('login','matchmaking','commerce','relationship','news','stats','chat','telemetry')
$PublicEnvs = @('prod','staging')
$CorpEnvs   = @('dev','romain','billy','kyle','fidelity')

$Hostnames = New-Object System.Collections.Generic.List[string]

foreach ($e in $PublicEnvs) {
    $Hostnames.Add("$e.radicalheights.com")
    foreach ($s in $Services) { $Hostnames.Add("$s.$e.radicalheights.com") }
}
foreach ($e in $CorpEnvs) {
    $Hostnames.Add("$e.rnr.corp.bosskey.com")
    foreach ($s in $Services) { $Hostnames.Add("$s.$e.rnr.corp.bosskey.com") }
}
$Hostnames.Add('radicalheights.com')
$Hostnames.Add('www.radicalheights.com')
$Hostnames.Add('hair1.corp.bosskey.com')

$Hostnames = $Hostnames | Sort-Object -Unique

# =============================================================== REMOVE =======

if ($Remove) {
    Write-Host 'Removing RNR offline setup...' -ForegroundColor Cyan

    # 1. hosts file
    if (Test-Path $HostsFile) {
        $lines = Get-Content $HostsFile
        $out = New-Object System.Collections.Generic.List[string]
        $skip = $false
        foreach ($line in $lines) {
            if ($line.Trim() -eq $BeginMarker) { $skip = $true;  continue }
            if ($line.Trim() -eq $EndMarker)   { $skip = $false; continue }
            if (-not $skip) { $out.Add($line) }
        }
        Set-Content -Path $HostsFile -Value $out -Encoding ASCII
        Write-Host '  hosts file   : RNR block removed' -ForegroundColor Green
    }

    # 2. CA bundle
    $backup = "$GameCaBundle.rnr-backup"
    if (Test-Path $backup) {
        Copy-Item $backup $GameCaBundle -Force
        Write-Host '  lawbreakers-ca.pem : restored from backup' -ForegroundColor Green
    } else {
        Write-Host '  lawbreakers-ca.pem : no backup found, left as-is' -ForegroundColor Yellow
    }

    # 3. root store
    $found = Get-ChildItem Cert:\LocalMachine\Root |
             Where-Object { $_.Subject -like "$CaSubject*" }
    foreach ($c in $found) {
        Remove-Item -Path "Cert:\LocalMachine\Root\$($c.Thumbprint)" -Force
        Write-Host "  cert store   : removed $($c.Thumbprint)" -ForegroundColor Green
    }
    if (-not $found) {
        Write-Host '  cert store   : nothing to remove' -ForegroundColor Yellow
    }

    Write-Host ''
    Write-Host 'Done. Flush DNS with:  ipconfig /flushdns' -ForegroundColor Cyan
    exit 0
}

# =============================================================== INSTALL ======

Write-Host 'Installing RNR offline setup...' -ForegroundColor Cyan
Write-Host ''

# ---- 1. CA into the Windows root store (covers the CEF frontend) -------------

if (-not (Test-Path $CaPem)) {
    Write-Host "CA not found at: $CaPem" -ForegroundColor Red
    Write-Host 'Generate it first:  run.bat --certs-only' -ForegroundColor Yellow
    exit 1
}

$cert = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2($CaPem)
Write-Host "  CA subject   : $($cert.Subject)"
Write-Host "  CA thumbprint: $($cert.Thumbprint)"

$already = Get-ChildItem Cert:\LocalMachine\Root |
           Where-Object { $_.Thumbprint -eq $cert.Thumbprint }

if ($already) {
    Write-Host '  cert store   : already installed' -ForegroundColor Yellow
} else {
    $store = New-Object System.Security.Cryptography.X509Certificates.X509Store('Root','LocalMachine')
    $store.Open('ReadWrite')
    $store.Add($cert)
    $store.Close()
    Write-Host '  cert store   : installed into LocalMachine\Root' -ForegroundColor Green
}

# ---- 2. append CA to the game's own libcurl trust bundle ---------------------

if (-not (Test-Path $GameCaBundle)) {
    Write-Host "  lawbreakers-ca.pem : NOT FOUND at $GameCaBundle" -ForegroundColor Red
    Write-Host '  (is RNRServer sitting directly inside the RNR folder?)' -ForegroundColor Yellow
} else {
    $backup = "$GameCaBundle.rnr-backup"
    if (-not (Test-Path $backup)) {
        Copy-Item $GameCaBundle $backup
        Write-Host "  backup       : $backup" -ForegroundColor Green
    }

    $bundleText = Get-Content $GameCaBundle -Raw
    $caText     = Get-Content $CaPem -Raw

    # Match on the base64 body so re-running is a no-op.
    $caBody = ($caText -split "`n" | Where-Object { $_ -notmatch 'CERTIFICATE-----' }) -join ''
    $caBody = $caBody.Trim()

    if ($caBody.Length -gt 40 -and $bundleText.Replace("`r",'').Replace("`n",'').Contains($caBody.Substring(0,40))) {
        Write-Host '  lawbreakers-ca.pem : CA already appended' -ForegroundColor Yellow
    } else {
        $append = "`n# RNR Local Root CA (added by setup.ps1)`n" + $caText.Trim() + "`n"
        Add-Content -Path $GameCaBundle -Value $append -Encoding ASCII -NoNewline
        Write-Host '  lawbreakers-ca.pem : CA appended' -ForegroundColor Green
    }
}

# ---- 3. hosts file ----------------------------------------------------------

$lines = @()
if (Test-Path $HostsFile) { $lines = Get-Content $HostsFile }

$clean = New-Object System.Collections.Generic.List[string]
$skip = $false
foreach ($line in $lines) {
    if ($line.Trim() -eq $BeginMarker) { $skip = $true;  continue }
    if ($line.Trim() -eq $EndMarker)   { $skip = $false; continue }
    if (-not $skip) { $clean.Add($line) }
}

while ($clean.Count -gt 0 -and [string]::IsNullOrWhiteSpace($clean[$clean.Count-1])) {
    $clean.RemoveAt($clean.Count-1)
}

$clean.Add('')
$clean.Add($BeginMarker)
foreach ($h in $Hostnames) {
    $clean.Add("127.0.0.1`t$h")
}
$clean.Add($EndMarker)

Set-Content -Path $HostsFile -Value $clean -Encoding ASCII
Write-Host "  hosts file   : $($Hostnames.Count) hostnames -> 127.0.0.1" -ForegroundColor Green

# ---- done -------------------------------------------------------------------

Write-Host ''
Write-Host 'Flushing DNS cache...' -ForegroundColor Cyan
ipconfig /flushdns | Out-Null

Write-Host ''
Write-Host 'Setup complete.' -ForegroundColor Green
Write-Host ''
Write-Host 'Next:' -ForegroundColor Cyan
Write-Host '  1. run.bat                 (leave it running)'
Write-Host '  2. launch the game'
Write-Host '  3. watch logs\requests-*.log and logs\unmatched.log'
Write-Host ''
Write-Host 'Undo everything with:  powershell -ExecutionPolicy Bypass -File setup.ps1 -Remove'
