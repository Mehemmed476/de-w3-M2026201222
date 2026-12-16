$ErrorActionPreference = 'Stop'
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONIOENCODING = 'utf-8'

Push-Location -LiteralPath $PSScriptRoot
try {
    Write-Output 'PS> whoami'
    whoami
    Write-Output 'PS> Get-Date'
    Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'
    Write-Output 'ID: M2026201222 | Generator: 2026201222'
    Write-Output 'PS> python load.py 2026201222'
    python load.py 2026201222
    if ($LASTEXITCODE -ne 0) { throw 'Yukleme ugursuz oldu.' }
    Write-Output 'PS> python analyze.py --output data/live-results'
    python analyze.py --output data/live-results
    if ($LASTEXITCODE -ne 0) { throw 'Sorgular ugursuz oldu.' }
}
finally {
    Pop-Location
}
