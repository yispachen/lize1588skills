param(
  [string]$SkillsRoot = "$env:USERPROFILE\.codex\skills",
  [string]$SkillName = "",
  [string]$Query = ""
)

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
$script = Join-Path $PSScriptRoot "diagnose_codex_skills.py"
if (-not (Test-Path -LiteralPath $script -PathType Leaf)) {
  throw "Python diagnostic helper not found: $script"
}

function Test-PythonRuntime {
  param(
    [string]$Command,
    [string[]]$PrefixArgs = @()
  )
  try {
    $testArgs = @()
    $testArgs += $PrefixArgs
    $testArgs += "--version"
    & $Command @testArgs > $null 2>&1
    return ($LASTEXITCODE -eq 0)
  } catch {
    return $false
  }
}

$pythonCommand = $null
$pythonPrefixArgs = @()
$runtimeCandidates = @()
if (-not [string]::IsNullOrWhiteSpace($env:CODEX_PYTHON)) {
  $runtimeCandidates += [pscustomobject]@{ Command = $env:CODEX_PYTHON; PrefixArgs = @() }
}
$python = Get-Command "python" -ErrorAction SilentlyContinue
if ($python) {
  $runtimeCandidates += [pscustomobject]@{ Command = $python.Source; PrefixArgs = @() }
}
$py = Get-Command "py" -ErrorAction SilentlyContinue
if ($py) {
  $runtimeCandidates += [pscustomobject]@{ Command = $py.Source; PrefixArgs = @("-3") }
}
$bundledPython = Join-Path $env:USERPROFILE ".cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if (Test-Path -LiteralPath $bundledPython -PathType Leaf) {
  $runtimeCandidates += [pscustomobject]@{ Command = $bundledPython; PrefixArgs = @() }
}

foreach ($candidate in $runtimeCandidates) {
  if (Test-PythonRuntime -Command $candidate.Command -PrefixArgs $candidate.PrefixArgs) {
    $pythonCommand = $candidate.Command
    $pythonPrefixArgs = $candidate.PrefixArgs
    break
  }
}
if (-not $pythonCommand) {
  throw "Python runtime not found. Install Python, set CODEX_PYTHON, or use the Codex bundled runtime."
}

$argsList = New-Object System.Collections.Generic.List[string]
foreach ($arg in $pythonPrefixArgs) {
  [void]$argsList.Add($arg)
}
[void]$argsList.Add($script)
[void]$argsList.Add("--skills-root")
[void]$argsList.Add($SkillsRoot)
if (-not [string]::IsNullOrWhiteSpace($SkillName)) {
  [void]$argsList.Add("--skill-name")
  [void]$argsList.Add($SkillName)
}
if (-not [string]::IsNullOrWhiteSpace($Query)) {
  [void]$argsList.Add("--query")
  [void]$argsList.Add($Query)
}
& $pythonCommand @argsList
exit $LASTEXITCODE
