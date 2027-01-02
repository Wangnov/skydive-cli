[CmdletBinding()]
param([ValidateSet('codex','claude','antigravity','agy','none')][string]$Agent='none',[switch]$SkillOnly)
$ErrorActionPreference='Stop'
$roots=@{codex='.agents';claude='.claude';antigravity='.gemini\antigravity';agy='.gemini\antigravity-cli'}
function IsLink($path) {
    $item=Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
    return ($null -ne $item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint))
}
if (!$SkillOnly) {
    $arch=if ($env:PROCESSOR_ARCHITEW6432) {$env:PROCESSOR_ARCHITEW6432} else {$env:PROCESSOR_ARCHITECTURE}
    if ($arch -ne 'AMD64' -or [Environment]::OSVersion.Platform -ne 'Win32NT') {throw 'Windows x64 required.'}
    $bin=Join-Path $HOME '.local\bin'
    $dst=Join-Path $bin 'skydive.exe'
    $src=Join-Path $PSScriptRoot 'skydive.exe'
    $old=Get-Command skydive -ErrorAction SilentlyContinue
    if ($old -and $old.Source -ne $dst) {throw "Use the existing installation channel: $($old.Source)"}
    if ((IsLink $dst) -or (IsLink "$dst.sha256")) {throw 'Preserved existing link.'}
    $hash=(Get-FileHash -LiteralPath $src).Hash
    $known=@($hash,'3DC872ACE7E9EAA71798FB88B631AE658BB73E66E996F807B3610A531729F5C1','CD1E6BBE1B331BCBDD0759194DF31BA18E41742B4D58847ACEAE33860B87434D','A7042FFB435F3DF0593ABE4CB8C5B96207279B92965D588B259CCF5573A10B3E')
    if (Test-Path -LiteralPath "$dst.sha256") {$known+=Get-Content -LiteralPath "$dst.sha256"}
    if ((Test-Path -LiteralPath $dst) -and $known -notcontains (Get-FileHash -LiteralPath $dst).Hash) {throw "Preserved unmanaged $dst"}
    [IO.Directory]::CreateDirectory($bin) | Out-Null
    if ($src -ne $dst) {[IO.File]::Copy($src,$dst,$true)}
    [IO.File]::WriteAllText("$dst.sha256",$hash)
    $userPath=[string][Environment]::GetEnvironmentVariable('Path','User')
    if (($userPath -split ';') -notcontains $bin) {
        [Console]::Error.WriteLine("Adding $bin to the user PATH.")
        [Environment]::SetEnvironmentVariable('Path',(($userPath.TrimEnd(';')+';'+$bin).TrimStart(';')),'User')
    }
    $env:Path="$bin;$env:Path"
    & $dst --version
    if ($LASTEXITCODE) {throw 'Version check failed'}
}
if ($Agent -ne 'none') {
    $dir=Join-Path $HOME ($roots[$Agent]+'\skills\skydive')
    $file=Join-Path $dir 'SKILL.md'
    $source=Join-Path $PSScriptRoot 'skills\skydive\SKILL.md'
    if ((IsLink $dir) -or (IsLink $file)) {Write-Warning "Preserved link $file"; return}
    $hashes=@(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'skill-hashes.txt'))
    $hashes+=(Get-FileHash -LiteralPath $source).Hash
    if ((Test-Path -LiteralPath $file) -and $hashes -notcontains (Get-FileHash -LiteralPath $file).Hash) {Write-Warning "Preserved custom skill $file"; return}
    [IO.Directory]::CreateDirectory($dir) | Out-Null
    [IO.File]::Copy($source,$file,$true)
    Write-Output $file
}
