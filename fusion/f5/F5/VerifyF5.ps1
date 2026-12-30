# PowerShell 7. Local recheck with the workspace toolchain. No downloads.
param([string]$ToolRoot)
$ErrorActionPreference = 'Stop'
if (-not $ToolRoot) { $ToolRoot = Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) 'work' }
$work = (Resolve-Path -LiteralPath $ToolRoot).Path
$mathlib = Join-Path $work 'm'
$lean = Join-Path $work 'lean-4.24.0-windows/bin/lean.exe'
$build = Join-Path $work 'leancheckF5'
$null = New-Item -ItemType Directory -Path $build -Force
$original = $env:LEAN_PATH
Push-Location -LiteralPath $PSScriptRoot
try {
    $paths = @($build, (Join-Path $mathlib '.lake/build/lib/lean'))
    $paths += @(Get-ChildItem -LiteralPath (Join-Path $mathlib '.lake/packages') -Directory |
        ForEach-Object { Join-Path $_.FullName '.lake/build/lib/lean' })
    $env:LEAN_PATH = $paths -join [IO.Path]::PathSeparator
    & $lean --version
    $rev = git -C $mathlib rev-parse HEAD
    if ($rev -ne 'f897ebcf72cd16f89ab4577d0c826cd14afaafc7') { throw 'Unexpected Mathlib revision' }
    Write-Output "Mathlib v4.24.0 $rev"
    foreach ($name in @('FusionFive')) {
        $source = "$name.lean"
        $expected = @{ FusionFive=8 }[$name]
        $hash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
        Write-Output "$source SHA256 $hash"
        $nt = @(Select-String -LiteralPath $source -Pattern '^theorem ').Count
        $names = @(Select-String -LiteralPath $source -Pattern '^#print axioms ' |
            ForEach-Object { $_.Line.Substring(14).Trim() } | Sort-Object -Unique)
        if ($nt -ne $expected -or $names.Count -ne $nt) { throw 'Unexpected theorem count' }
        $result = & $lean -j 4 -DwarningAsError=true -o (Join-Path $build "$name.olean") $source 2>&1
        $status = $LASTEXITCODE
        $result | ForEach-Object { Write-Output "$_" }
        if ($status -ne 0) { throw "Lean exit $status" }
        $log = $result -join ' '
        if ($log -match 'sorryAx|admitAx|ofReduceBool|ofReduceNat') { throw 'Unexpected axiom dependency' }
        foreach ($decl in $names) {
            if (-not $log.Contains("'$decl' depends on axioms") -and
                -not $log.Contains("'$decl' does not depend on any axioms")) { throw "Missing report for $decl" }
        }
        if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $hash) { throw 'Source changed' }
        Write-Output "PASS $source | Lean exit $status | $nt theorems | $nt axiom reports"
    }
} finally {
    $env:LEAN_PATH = $original
    Pop-Location
}
