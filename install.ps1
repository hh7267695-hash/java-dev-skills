<#
.SYNOPSIS
  Install Java Dev Skills into ONE project (project scope only). Never touches ~/.claude, ~/.codex or ~/.agents.
.EXAMPLE
  .\install.ps1 -Target C:\path\to\my-project -Tool all -WithInstructions
#>
param(
  [Parameter(Mandatory = $true)][string]$Target,
  [ValidateSet('claude', 'codex', 'all')][string]$Tool = 'claude',
  [switch]$Force,
  [switch]$DryRun,
  [switch]$WithInstructions
)
$ErrorActionPreference = 'Stop'
$Src = $PSScriptRoot
if (-not (Test-Path -LiteralPath $Target -PathType Container)) { throw "Target '$Target' is not a directory" }
$Target = (Resolve-Path -LiteralPath $Target).Path.TrimEnd('\', '/')
function Test-ReparsePoint([string]$p) {
  if (-not (Test-Path -LiteralPath $p)) { return $false }
  return [bool]((Get-Item -LiteralPath $p -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)
}
if (Test-ReparsePoint $Target) { throw "Target '$Target' is a symbolic link or junction; pass the real project directory" }
$sep = [IO.Path]::DirectorySeparatorChar
# Every existing component between the target and a destination must be a real directory (no symlink/junction).
function Assert-SafePath([string]$path) {
  $full = [IO.Path]::GetFullPath($path)
  if (-not $full.StartsWith($Target + $sep, [StringComparison]::OrdinalIgnoreCase)) { throw "'$full' is outside the target project" }
  $cur = $Target
  foreach ($part in (($full.Substring($Target.Length + 1)) -split '[\\/]' | Where-Object { $_ })) {
    $cur = Join-Path $cur $part
    if (Test-ReparsePoint $cur) { throw "'$cur' is a symbolic link or junction; refusing to write through it" }
  }
}
foreach ($dir in @('.claude', 'codex')) {
  $links = Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot $dir) -Recurse -Force -ErrorAction SilentlyContinue |
    Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint }
  if ($links) { throw "Package contains links ($($links[0].FullName)); refusing to install" }
}
$HomeDir = [Environment]::GetFolderPath('UserProfile').TrimEnd('\', '/')
foreach ($bad in @($HomeDir, "$HomeDir\.claude*", "$HomeDir\.codex*", "$HomeDir\.agents*", $Src.TrimEnd('\', '/'))) {
  if ($Target -like $bad) { throw "Refusing to install into '$Target' (global scope or package itself)" }
}
$script:copied = 0; $script:skipped = 0
function Install-Dir([string]$from, [string]$to) {
  Assert-SafePath $to
  if (-not $DryRun) { New-Item -ItemType Directory -Force -Path $to | Out-Null; Assert-SafePath $to }
  foreach ($item in Get-ChildItem -LiteralPath $from) {
    $dest = Join-Path $to $item.Name
    Assert-SafePath $dest
    if ((Test-Path -LiteralPath $dest) -and -not $Force) { Write-Host "skip   $dest (exists; use -Force)"; $script:skipped++; continue }
    if ($DryRun) { Write-Host "[dry-run] copy $($item.Name) -> $to"; continue }
    if (Test-Path -LiteralPath $dest) { Remove-Item -LiteralPath $dest -Recurse -Force }
    Copy-Item -LiteralPath $item.FullName -Destination $dest -Recurse
    Write-Host "copy   $dest"; $script:copied++
  }
}
function Add-Instructions([string]$file, [string]$snippet) {
  $path = Join-Path $Target $file
  Assert-SafePath $path
  if ((Test-Path $path) -and (Select-String -Path $path -Pattern 'java-dev-skills:begin' -Quiet)) { Write-Host "skip   $file (section present)"; return }
  if ($DryRun) { Write-Host "[dry-run] append $snippet to $file"; return }
  Add-Content -Path $path -Value (Get-Content -Raw (Join-Path $Src "templates\$snippet")) -Encoding utf8
  Write-Host "append $file"
}
if ($Tool -in 'claude', 'all') {
  Install-Dir (Join-Path $Src '.claude\skills') (Join-Path $Target '.claude\skills')
  Install-Dir (Join-Path $Src '.claude\agents') (Join-Path $Target '.claude\agents')
  if ($WithInstructions) { Add-Instructions 'CLAUDE.md' 'CLAUDE.md.snippet' }
}
if ($Tool -in 'codex', 'all') {
  Install-Dir (Join-Path $Src '.claude\skills') (Join-Path $Target '.agents\skills')
  Install-Dir (Join-Path $Src 'codex\agents') (Join-Path $Target '.codex\agents')
  if ($WithInstructions) { Add-Instructions 'AGENTS.md' 'AGENTS.md.snippet' }
}
Write-Host "done ($Tool): $script:copied copied, $script:skipped skipped -> $Target"
