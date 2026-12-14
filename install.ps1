<#
.SYNOPSIS
  Install the abinitio-to-python skill for GitHub Copilot, Devin (.agents), and Antigravity.
.EXAMPLE
  .\install.ps1
  .\install.ps1 -Target copilot -Scope project
  irm https://raw.githubusercontent.com/shrikantpardhi/abinitio-to-python-skill/main/install.ps1 | iex
#>
param(
  [ValidateSet("copilot", "devin", "antigravity", "all")]
  [string]$Target = "all",

  [ValidateSet("user", "project")]
  [string]$Scope = "user"
)

$ErrorActionPreference = "Stop"
$RepoUrl = "https://github.com/shrikantpardhi/abinitio-to-python-skill.git"
$SkillName = "abinitio-to-python"
$TmpDir = $null

try {
  if (Test-Path ".github\skills\$SkillName\SKILL.md") {
    $SrcRoot = (Get-Location).Path
  } else {
    $TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("abinitio-skill-" + [Guid]::NewGuid().ToString("N"))
    git clone --depth 1 $RepoUrl $TmpDir | Out-Null
    $SrcRoot = $TmpDir
  }

  $SkillSrc = Join-Path $SrcRoot ".github\skills\$SkillName"

  function Copy-SkillBundle([string]$Dest) {
    $resolvedSrc = (Resolve-Path $SkillSrc).Path
    if (Test-Path $Dest) {
      $resolvedDest = (Resolve-Path $Dest).Path
      if ($resolvedSrc -eq $resolvedDest) {
        Write-Host "Skill already in place -> $Dest"
        return
      }
    }
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    Copy-Item -Path "$SkillSrc\*" -Destination $Dest -Recurse -Force
    Write-Host "Installed skill -> $Dest"
  }

  if ($Target -in @("copilot", "all")) {
    $dest = if ($Scope -eq "project") { ".github\skills\$SkillName" } else { Join-Path $env:USERPROFILE ".copilot\skills\$SkillName" }
    Copy-SkillBundle $dest
  }

  if ($Target -in @("devin", "all")) {
    $dest = if ($Scope -eq "project") { ".agents\skills\$SkillName" } else { Join-Path $env:USERPROFILE ".agents\skills\$SkillName" }
    Copy-SkillBundle $dest
    if ($Scope -eq "project") {
      $srcDevin = Join-Path $SrcRoot ".devin\abinitio-migration.md"
      $dstDevin = ".devin\abinitio-migration.md"
      if (-not (Test-Path $dstDevin) -or ((Resolve-Path $srcDevin).Path -ne (Resolve-Path $dstDevin).Path)) {
        New-Item -ItemType Directory -Force -Path ".devin" | Out-Null
        Copy-Item -Path $srcDevin -Destination $dstDevin -Force
      }
    }
  }

  if ($Target -in @("antigravity", "all")) {
    $pluginDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\$SkillName"
    New-Item -ItemType Directory -Force -Path (Join-Path $pluginDir "rules"), (Join-Path $pluginDir "skills\$SkillName") | Out-Null
    Copy-Item -Path "$SkillSrc\*" -Destination (Join-Path $pluginDir "skills\$SkillName") -Recurse -Force
    @'
{
  "name": "abinitio-to-python",
  "displayName": "Ab Initio to Python Migration",
  "version": "1.0.0",
  "description": "Analyze Ab Initio artifacts (.ksh, .sh, .cfg, .dat, .graph, .mp, .xfr, .dml, .lkp), generate full migration documentation, redesign flows into YAML specs, and build Polars/PyArrow jobs for OpenShift & CI/CD."
}
'@ | Set-Content -Path (Join-Path $pluginDir "plugin.json") -Encoding UTF8
    Copy-Item -Path (Join-Path $SrcRoot ".github\copilot-instructions.md") -Destination (Join-Path $pluginDir "rules\AGENTS.md") -Force
    Write-Host "Installed Antigravity plugin -> $pluginDir"
  }

  Write-Host "Done! Open a new agent session to use '$SkillName'."
}
finally {
  if ($TmpDir -and (Test-Path $TmpDir)) {
    Remove-Item -Path $TmpDir -Recurse -Force -ErrorAction SilentlyContinue
  }
}
