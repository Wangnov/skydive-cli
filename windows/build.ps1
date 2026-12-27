[CmdletBinding()]
param([switch]$Install,[switch]$Tests,[string]$OutputDir)
$ErrorActionPreference = 'Stop'
if ($Install -and $Tests) { throw 'Build tests and install in separate invocations.' }
if (![Environment]::Is64BitOperatingSystem) { throw 'Windows x64 required.' }
$fw = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319"
$importer = "${env:ProgramFiles(x86)}\Microsoft SDKs\Windows\v10.0A\bin\NETFX 4.8 Tools\x64\TlbImp.exe"
if (!(Test-Path -LiteralPath $importer)) { throw 'Install the .NET Framework 4.8 SDK (Visual Studio Installer).' }
$build = if ($OutputDir) { $OutputDir } else { Join-Path $PSScriptRoot 'build' }
New-Item -ItemType Directory -Path $build -Force | Out-Null
$interop = Join-Path $build 'UIANative.dll'
if (!(Test-Path -LiteralPath $interop)) {
    & $importer "$env:WINDIR\System32\UIAutomationCore.dll" "/out:$interop" /namespace:UIA /silent /machine:X64
    if ($LASTEXITCODE) { throw 'UI Automation import failed' }
}
$refs = @("/link:$interop","/r:System.Security.dll","/r:System.Web.Extensions.dll")
$files = @('Native.cs','ActiveStore.cs','Client.cs','TaskStore.cs','Ticket.cs','Program.cs') | ForEach-Object {Join-Path $PSScriptRoot $_}
if ($Tests) {
    $files += (Join-Path $PSScriptRoot 'Tests.cs')
    $files += '/main:Tests'
    $out = Join-Path $build 'tests.exe'
} else {
    $out = Join-Path $build 'skydive.exe'
}
& "$fw\csc.exe" /nologo /optimize+ /platform:x64 /codepage:65001 /target:exe "/out:$out" @refs @files
if ($LASTEXITCODE) { throw 'Compilation failed' }
if ($Tests) {
    & $out
    if ($LASTEXITCODE) { throw 'Tests failed' }
} elseif ($Install) {
    $dest = Join-Path $env:USERPROFILE '.local\bin'
    if (Get-Command skydive -All -ErrorAction SilentlyContinue) {throw 'skydive already exists in PATH'}
    New-Item -ItemType Directory -Path $dest -Force | Out-Null
    $target = Join-Path $dest 'skydive.exe'
    [IO.File]::Copy($out,$target,$false)
    Write-Output $target
} else { Write-Output $out }
