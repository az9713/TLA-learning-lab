param(
  [Parameter(Mandatory = $true)][string]$TlcJar,
  [string]$Java = 'java',
  [string]$ProjectFilter = '*',
  [string]$OutputDirectory = (Join-Path ([System.IO.Path]::GetTempPath()) 'tla-learning-lab-results')
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$TlcJar = (Resolve-Path -LiteralPath $TlcJar).Path
[System.IO.Directory]::CreateDirectory($OutputDirectory) | Out-Null
$results = @()
$previousReport = Join-Path $OutputDirectory 'results.json'
if ($ProjectFilter -ne '*' -and (Test-Path -LiteralPath $previousReport)) {
  $results = @((Get-Content -LiteralPath $previousReport -Raw | ConvertFrom-Json).results | Where-Object { $_.project -notlike $ProjectFilter })
}
$folders = @(Get-ChildItem -LiteralPath (Join-Path $projectRoot 'models') -Directory | Where-Object { $_.Name -like $ProjectFilter } | Sort-Object Name)
if ($folders.Count -eq 0) { throw 'ProjectFilter matched no model directories' }
foreach ($folder in $folders) {
  $module = @(Get-ChildItem -LiteralPath $folder.FullName -Filter '*.tla' -File)
  if ($module.Count -ne 1) { throw "Expected one module in $($folder.Name)" }
  foreach ($mode in @('safe', 'broken', 'liveness')) {
    $label = "$($folder.Name)-$mode"
    $metadata = Join-Path $OutputDirectory "$label-states"
    $log = Join-Path $OutputDirectory "$label.log"
    $psi = [System.Diagnostics.ProcessStartInfo]::new()
    $psi.FileName = $Java
    $psi.WorkingDirectory = $folder.FullName
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    foreach ($argument in @('-XX:+UseParallelGC','-cp',$TlcJar,'tlc2.TLC','-workers','1','-config',"$mode.cfg",'-metadir',$metadata,$module[0].Name)) {
      $psi.ArgumentList.Add($argument)
    }
    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $psi
    $timer = [System.Diagnostics.Stopwatch]::StartNew()
    try {
      [void]$process.Start()
      $stdout = $process.StandardOutput.ReadToEndAsync()
      $stderr = $process.StandardError.ReadToEndAsync()
      if (-not $process.WaitForExit(120000)) {
        $process.Kill($true)
        throw "TLC exceeded 120 seconds for $label"
      }
      $text = $stdout.GetAwaiter().GetResult() + $stderr.GetAwaiter().GetResult()
      $exitCode = $process.ExitCode
    } finally { $process.Dispose(); $timer.Stop() }
    [System.IO.File]::WriteAllText($log, $text, [System.Text.UTF8Encoding]::new($false))
    $expectedInvariant = if ($folder.Name -eq '09-retry') { 'AtMostOne' } else { 'Safety' }
    if ($mode -eq 'broken') {
      $passed = ($exitCode -eq 12) -and ($text -match "Invariant $expectedInvariant is violated") -and ($text -notmatch 'Invariant TypeOK is violated')
      $outcome = if ($passed) { "Expected $expectedInvariant violation" } else { 'Unexpected failure or no witness' }
    } else {
      $passed = ($exitCode -eq 0) -and ($text -match 'Model checking completed. No error has been found.')
      $outcome = if ($passed) { 'Completed without errors' } else { 'Check failed' }
    }
    $states = [regex]::Match($text, '([\d,]+) states generated, ([\d,]+) distinct states found')
    $result = [pscustomobject]@{
      project = $folder.Name; mode = $mode; passed = [bool]$passed
      modelSha256 = (Get-FileHash -LiteralPath $module[0].FullName -Algorithm SHA256).Hash
      configSha256 = (Get-FileHash -LiteralPath (Join-Path $folder.FullName ($mode + '.cfg')) -Algorithm SHA256).Hash
      outcome = $outcome; exitCode = $exitCode
      generated = if ($states.Success) { $states.Groups[1].Value } else { $null }
      distinct = if ($states.Success) { $states.Groups[2].Value } else { $null }
      seconds = [Math]::Round($timer.Elapsed.TotalSeconds, 2)
    }
    $results += $result
    Write-Output "$label : $outcome"
    if (-not $passed) { Write-Output ($text -split "\r?\n" | Select-Object -Last 24) }
  }
}
$report = [pscustomobject]@{
  checkedAtUtc = [DateTime]::UtcNow.ToString('o')
  checker = 'TLC 2.19 (official TLA+ tools release 1.7.4)'
  jarSha256 = (Get-FileHash -LiteralPath $TlcJar -Algorithm SHA256).Hash
  workers = 1; results = $results
}
$report | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $OutputDirectory 'results.json') -Encoding utf8
if (@($results | Where-Object { -not $_.passed }).Count -gt 0) { exit 1 }
exit 0
