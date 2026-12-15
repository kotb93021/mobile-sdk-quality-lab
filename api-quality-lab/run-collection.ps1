# Starts the training API on an ephemeral loopback port, runs the local collection,
# then stops only the server process this script started.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$cli = Get-ChildItem -Path (Join-Path $root ".tools") -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -in @("postman.exe", "postman-cli.exe") } |
    Select-Object -First 1
if (-not $cli) {
    Write-Output "BLOCKER: project-local postman.exe was not found under api-quality-lab/.tools"
    exit 2
}

$reportDir = Join-Path $root "reports"
New-Item -ItemType Directory -Force -Path $reportDir | Out-Null
$stdoutPath = Join-Path $reportDir "server-stdout.txt"
$stderrPath = Join-Path $reportDir "server-stderr.txt"
if (Test-Path $stdoutPath) { Remove-Item $stdoutPath -Force }
if (Test-Path $stderrPath) { Remove-Item $stderrPath -Force }

$database = Join-Path $reportDir ("catalog-" + [guid]::NewGuid().ToString("n") + ".sqlite")
$server = Start-Process -FilePath "python" `
    -ArgumentList @("server.py", "--port", "0", "--database", $database) `
    -WorkingDirectory $root `
    -PassThru `
    -RedirectStandardOutput $stdoutPath `
    -RedirectStandardError $stderrPath `
    -WindowStyle Hidden

$collectionExit = 1
$probeExit = 1
try {
    $deadline = (Get-Date).AddSeconds(15)
    $port = $null
    while ((Get-Date) -lt $deadline) {
        if ($server.HasExited) {
            Write-Output "BLOCKER: training server exited before it was ready"
            exit 2
        }
        if (Test-Path $stdoutPath) {
            $text = Get-Content -Path $stdoutPath -Raw -ErrorAction SilentlyContinue
            if ($text -match "LISTENING 127\.0\.0\.1 (\d+)") {
                $port = $Matches[1]
                break
            }
        }
        Start-Sleep -Milliseconds 200
    }
    if (-not $port) {
        Write-Output "BLOCKER: training server did not report a loopback port"
        exit 2
    }

    $baseUrl = "http://127.0.0.1:$port"
    $healthDeadline = (Get-Date).AddSeconds(5)
    $healthy = $false
    while ((Get-Date) -lt $healthDeadline) {
        try {
            $health = Invoke-WebRequest -Uri "$baseUrl/health" -UseBasicParsing -TimeoutSec 2
            if ($health.StatusCode -eq 200) { $healthy = $true; break }
        } catch {
            Start-Sleep -Milliseconds 200
        }
    }
    if (-not $healthy) {
        Write-Output "BLOCKER: GET /health did not return 200"
        exit 2
    }
    Write-Output "READY $baseUrl"

    & python (Join-Path $root "probes.py") $baseUrl
    $probeExit = $LASTEXITCODE

    Remove-Item Env:POSTMAN_API_KEY -ErrorAction SilentlyContinue
    $env:POSTMAN_CLI_SKIP_UPDATE_CHECK = "1"
    $cliLog = Join-Path $reportDir "collection-cli.txt"
    $cliErr = Join-Path $reportDir "collection-cli-err.txt"
    $runner = Start-Process -FilePath $cli.FullName -ArgumentList @(
        "collection", "run", (Join-Path $root "postman\story-catalog.postman_collection.json"),
        "--environment", (Join-Path $root "postman\local-loopback.postman_environment.json"),
        "--env-var", "base_url=$baseUrl",
        "--no-report-events",
        "--disable-unicode",
        "--output", $reportDir,
        "--timeout-request", "10000"
    ) -Wait -PassThru -NoNewWindow -RedirectStandardOutput $cliLog -RedirectStandardError $cliErr
    $collectionExit = $runner.ExitCode
    if (Test-Path $cliLog) { Get-Content $cliLog }
    if (Test-Path $cliErr) { Get-Content $cliErr }
    Write-Output "COLLECTION_EXIT $collectionExit"
    Write-Output "PROBE_EXIT $probeExit"
} finally {
    if ($server -and -not $server.HasExited) {
        Stop-Process -Id $server.Id -Force
        $server.WaitForExit(5000) | Out-Null
    }
    foreach ($suffix in @("", "-wal", "-shm")) {
        $candidate = "$database$suffix"
        if (Test-Path $candidate) { Remove-Item $candidate -Force }
    }
    Write-Output "SERVER_STOPPED $($server.Id)"
    Write-Output "DATABASE_REMOVED"
}

if ($collectionExit -ne 0) { exit $collectionExit }
if ($probeExit -ne 0) { exit $probeExit }
exit 0
