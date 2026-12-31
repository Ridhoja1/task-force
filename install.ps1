<#
.SYNOPSIS
  Zero-dependency Windows installer for task-force (spec-ops C2 doctrine).
.DESCRIPTION
  Installs task-force runtime files for Antigravity (agy), Claude Code, OpenAI Codex,
  OpenCode, or Cursor. Uses local checkout when run inside the repository (inspection-first),
  or downloads a pinned release archive from GitHub.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File install.ps1 -DryRun -Target all
  powershell -ExecutionPolicy Bypass -File install.ps1 -Target agy -Yes
#>
param(
  [string]$Target = "auto",
  [string]$Tag = "v0.3.5",
  [string]$HomeDir = $HOME,
  [switch]$DryRun,
  [switch]$Yes,
  [switch]$Uninstall
)

$ErrorActionPreference = "Stop"

function Resolve-SourceRoot {
  param([string]$PinnedTag)
  if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot "plugin.json"))) {
    return @{ Root = $PSScriptRoot; TempDir = $null }
  }
  $tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("tf_install_" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
  New-Item -ItemType Directory -Path $tmp -Force | Out-Null
  $zipPath = Join-Path $tmp "task-force.zip"
  $url = "https://github.com/Ridhoja1/task-force/archive/refs/tags/$PinnedTag.zip"
  Write-Host "[FETCH] Downloading pinned release $PinnedTag from $url ..."
  Invoke-WebRequest -Uri $url -OutFile $zipPath -UseBasicParsing
  Expand-Archive -Path $zipPath -DestinationPath $tmp -Force
  $extracted = Get-ChildItem -Path $tmp -Directory | Where-Object { Test-Path (Join-Path $_.FullName "plugin.json") } | Select-Object -First 1
  if (-not $extracted) {
    throw "Could not locate plugin.json in downloaded release archive."
  }
  return @{ Root = $extracted.FullName; TempDir = $tmp }
}

$Targets = [ordered]@{
  agy      = @{ Label = "Antigravity (CLI & IDE)"; Detect = (Join-Path $HomeDir ".gemini\config");        Dest = (Join-Path $HomeDir ".gemini\config\plugins\task-force"); Mode = "full" }
  claude   = @{ Label = "Claude Code";             Detect = (Join-Path $HomeDir ".claude");               Dest = (Join-Path $HomeDir ".claude\skills\spec-ops");             Mode = "skill" }
  codex    = @{ Label = "OpenAI Codex CLI";        Detect = (Join-Path $HomeDir ".codex");                Dest = (Join-Path $HomeDir ".codex\skills\spec-ops");              Mode = "skill" }
  opencode = @{ Label = "OpenCode CLI";            Detect = (Join-Path $HomeDir ".config\opencode");      Dest = (Join-Path $HomeDir ".config\opencode\skills\spec-ops");    Mode = "skill" }
  cursor   = @{ Label = "Cursor";                  Detect = (Join-Path $HomeDir ".cursor");               Dest = (Join-Path $HomeDir ".cursor\skills\spec-ops");             Mode = "skill" }
}

$Selected = @()
if ($Target -eq "all") {
  $Selected = @($Targets.Keys)
} elseif ($Target -eq "auto") {
  foreach ($k in $Targets.Keys) {
    if (Test-Path $Targets[$k].Detect) { $Selected += $k }
  }
  if ($Selected.Count -eq 0) { $Selected = @("agy") }
} else {
  foreach ($raw in ($Target -split ",")) {
    $k = $raw.Trim().ToLowerInvariant()
    if (-not $k) { continue }
    if (-not $Targets.Contains($k)) {
      throw "Unsupported target '$k'. Valid: auto, all, $($Targets.Keys -join ', ')"
    }
    $Selected += $k
  }
}

$Action = if ($Uninstall) { "UNINSTALL" } else { "INSTALL" }
Write-Host ("task-force {0} ({1}{2})" -f $Tag, $Action, $(if ($DryRun) { " DRY-RUN" } else { "" }))
foreach ($k in $Selected) {
  $t = $Targets[$k]
  Write-Host ("  [{0}] {1} ({2}) -> {3}" -f $k, $t.Label, $t.Mode, $t.Dest)
}

if (-not $DryRun -and -not $Yes) {
  $ans = Read-Host "Proceed with these paths? [Y/n]"
  if ($ans -and $ans.Trim().ToLowerInvariant() -notin @("y", "yes")) {
    Write-Host "Canceled. Zero files modified."
    exit 0
  }
}

if ($Uninstall) {
  foreach ($k in $Selected) {
    $dest = $Targets[$k].Dest
    if (Test-Path $dest) {
      if (-not $DryRun) { Remove-Item -Recurse -Force $dest }
      Write-Host ("  {0}: {1}" -f $(if ($DryRun) { "[DRY-RUN] Would remove" } else { "Removed" }), $dest)
    } else {
      Write-Host "  Already absent: $dest"
    }
  }
  exit 0
}

$srcInfo = Resolve-SourceRoot -PinnedTag $Tag
try {
  $srcRoot = $srcInfo.Root
  $runtimeFiles = @(
    "plugin.json", "hooks.json", ".antigravity-plugin\marketplace.json", "rules\AGENTS.md",
    "hooks\ipb_map.py", "hooks\bingo_watchdog.py", "hooks\roe_gate.py",
    "assets\logo.svg", "assets\logo-light.svg", "assets\logo-dark.svg"
  ) + @("alpha","bravo","charlie","delta","echo","foxtrot","golf","hotel","india","juliet" | ForEach-Object { "agents\$_.md" })

  foreach ($k in $Selected) {
    $t = $Targets[$k]
    $count = 0
    if ($t.Mode -eq "full") {
      foreach ($rel in $runtimeFiles) {
        $s = Join-Path $srcRoot $rel
        if (-not (Test-Path $s)) { continue }
        $d = Join-Path $t.Dest $rel
        if (-not $DryRun) {
          New-Item -ItemType Directory -Path (Split-Path $d -Parent) -Force | Out-Null
          Copy-Item -Path $s -Destination $d -Force
        }
        $count++
      }
      $skillSrc = Join-Path $srcRoot "skills\spec-ops"
      $skillDst = Join-Path $t.Dest "skills\spec-ops"
    } else {
      $skillSrc = Join-Path $srcRoot "skills\spec-ops"
      $skillDst = $t.Dest
    }
    foreach ($f in (Get-ChildItem -Path $skillSrc -Recurse -File | Where-Object { $_.FullName -notmatch "__pycache__|\.pyc$" })) {
      $relSub = $f.FullName.Substring($skillSrc.Length).TrimStart("\","/")
      $d = Join-Path $skillDst $relSub
      if (-not $DryRun) {
        New-Item -ItemType Directory -Path (Split-Path $d -Parent) -Force | Out-Null
        Copy-Item -Path $f.FullName -Destination $d -Force
      }
      $count++
    }
    Write-Host ("  {0} {1} runtime files -> {2}" -f $(if ($DryRun) { "[DRY-RUN] Would write" } else { "Installed" }), $count, $t.Dest)
  }

  if (-not $DryRun -and ($Selected -contains "agy") -and (Get-Command agy -ErrorAction SilentlyContinue)) {
    & agy plugin validate --strict $Targets["agy"].Dest 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
      Write-Host "  [OK] agy plugin validate --strict passed."
    }
  }
} finally {
  if ($srcInfo.TempDir -and (Test-Path $srcInfo.TempDir)) {
    Remove-Item -Recurse -Force $srcInfo.TempDir -ErrorAction SilentlyContinue
  }
}
