# Replays the Git practice lab in a temporary directory outside this repository.
# It does not change the main project history and it does not contact a remote host.
$ErrorActionPreference = "Stop"
$lab = Split-Path -Parent $MyInvocation.MyCommand.Path
$fixtures = Join-Path $lab "fixtures"
$evidenceDir = Join-Path $lab "evidence"
New-Item -ItemType Directory -Force -Path $evidenceDir | Out-Null
$root = Join-Path ([System.IO.Path]::GetTempPath()) ("msql-git-lab-" + [guid]::NewGuid().ToString("n"))
$lines = New-Object System.Collections.Generic.List[string]

function Write-Log {
    param([string]$Message)
    $slashRoot = $root.Replace("\", "/")
    $redacted = $Message.Replace($root, "<temp-lab>").Replace($slashRoot, "<temp-lab>")
    if ($env:USERNAME) { $redacted = $redacted.Replace($env:USERNAME, "<user>") }
    if ($env:COMPUTERNAME) { $redacted = $redacted.Replace($env:COMPUTERNAME, "<computer>") }
    $lines.Add($redacted)
    Write-Host $redacted
}

function Invoke-Git {
    param(
        [string]$Repo,
        [string[]]$GitArgs,
        [switch]$AllowFail
    )
    Write-Log ("git -C <repo> " + ($GitArgs -join " "))
    $previous = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & git -C $Repo -c user.name="Lab Learner" -c user.email="learner@example.test" -c commit.gpgsign=false @GitArgs 2>&1 |
        ForEach-Object { Write-Log ("  " + $_) }
    $code = $LASTEXITCODE
    $ErrorActionPreference = $previous
    Write-Log "exit $code"
    if (-not $AllowFail -and $code -ne 0) {
        throw "git failed ($code): $($GitArgs -join ' ')"
    }
    return $code
}

function Invoke-Python {
    param(
        [string]$Repo,
        [string]$Script
    )
    Write-Log "python $Script"
    $previous = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    Push-Location $Repo
    try {
        & python $Script 2>&1 | ForEach-Object { Write-Log ("  " + $_) }
        $code = $LASTEXITCODE
    }
    finally {
        Pop-Location
        $ErrorActionPreference = $previous
    }
    Write-Log "exit $code"
    return $code
}

function Copy-Fixture {
    param([string]$Name, [string]$Destination)
    $text = [System.IO.File]::ReadAllText((Join-Path $fixtures $Name))
    [System.IO.File]::WriteAllText($Destination, $text.Replace("`r`n", "`n"))
}

try {
    New-Item -ItemType Directory -Force -Path $root | Out-Null
    $practice = Join-Path $root "practice"
    Write-Log "SECTION fundamentals"
    Invoke-Git -Repo $root -GitArgs @("init", "-b", "main", $practice) | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("config", "--local", "user.name", "Lab Learner") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("config", "--local", "user.email", "learner@example.test") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("config", "--local", "core.autocrlf", "false") | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $practice "README.md"), "Practice catalog.`n")
    Invoke-Git -Repo $practice -GitArgs @("status", "--short") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("add", "README.md") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "describe the practice catalog") | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $practice "notes.txt"), "untracked lab note`n")
    Add-Content -Path (Join-Path $practice "README.md") -Value "Edited after the first commit." -Encoding utf8
    Invoke-Git -Repo $practice -GitArgs @("status", "--short") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("diff", "--", "README.md") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("add", "README.md") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("diff", "--cached", "--", "README.md") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("restore", "--staged", "README.md") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("status", "--short") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("diff", "--", "README.md") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("add", "README.md") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "record the catalog edit") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("add", "notes.txt") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "record a separate lab note") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("log", "--oneline", "--decorate") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("show", "-s", "--format=fuller", "HEAD") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("rev-parse", "--abbrev-ref", "HEAD") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("rev-parse", "HEAD") | Out-Null

    Write-Log "SECTION conflict"
    Copy-Fixture "expiry.py" (Join-Path $practice "expiry.py")
    Copy-Fixture "test_expiry.py" (Join-Path $practice "test_expiry.py")
    Invoke-Git -Repo $practice -GitArgs @("add", "expiry.py", "test_expiry.py") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "add expiration comparison and tests") | Out-Null
    $goodCode = Invoke-Python -Repo $practice -Script "test_expiry.py"
    if ($goodCode -ne 0) { throw "initial comparison tests failed" }

    Invoke-Git -Repo $practice -GitArgs @("switch", "-c", "branch-a") | Out-Null
    $expiryPath = Join-Path $practice "expiry.py"
    $expiryText = [System.IO.File]::ReadAllText($expiryPath)
    [System.IO.File]::WriteAllText($expiryPath, $expiryText.Replace("current >= expiry", "current > expiry"))
    Invoke-Git -Repo $practice -GitArgs @("add", "expiry.py") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "treat equal times as not expired") | Out-Null
    $branchATests = Invoke-Python -Repo $practice -Script "test_expiry.py"
    Write-Log "branch-a test exit $branchATests"
    if ($branchATests -ne 1) { throw "branch-a did not fail the equal-time requirement" }

    Invoke-Git -Repo $practice -GitArgs @("switch", "main") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("switch", "-c", "branch-b") | Out-Null
    $expiryText = [System.IO.File]::ReadAllText($expiryPath)
    [System.IO.File]::WriteAllText($expiryPath, $expiryText.Replace("current >= expiry", "current - expiry >= 0"))
    Invoke-Git -Repo $practice -GitArgs @("add", "expiry.py") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "compare by subtraction") | Out-Null
    $branchBTests = Invoke-Python -Repo $practice -Script "test_expiry.py"
    Write-Log "branch-b test exit $branchBTests"
    if ($branchBTests -ne 0) { throw "branch-b Python comparison did not pass" }

    Invoke-Git -Repo $practice -GitArgs @("switch", "branch-a") | Out-Null
    $mergeCode = Invoke-Git -Repo $practice -GitArgs @("merge", "branch-b") -AllowFail
    $conflictText = [System.IO.File]::ReadAllText($expiryPath)
    if ($mergeCode -eq 0 -or $conflictText -notmatch '<<<<<<<') {
        throw "expected a content conflict, merge exit was $mergeCode"
    }
    Write-Log "CONFLICT FILE"
    foreach ($conflictLine in ($conflictText -split "`n")) { Write-Log $conflictLine }
    Copy-Fixture "expiry.py" $expiryPath
    Invoke-Git -Repo $practice -GitArgs @("add", "expiry.py") | Out-Null
    $resolvedTests = Invoke-Python -Repo $practice -Script "test_expiry.py"
    if ($resolvedTests -ne 0) { throw "resolved comparison tests failed" }
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "merge branch-b and keep the comparison requirement") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("log", "--graph", "--oneline", "--decorate", "--all") | Out-Null

    Write-Log "SECTION fast-forward and three-way"
    Invoke-Git -Repo $practice -GitArgs @("switch", "main") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("merge", "--ff-only", "branch-a") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("switch", "-c", "docs-only") | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $practice "docs.txt"), "Documentation only.`n")
    Invoke-Git -Repo $practice -GitArgs @("add", "docs.txt") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "add a documentation note") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("switch", "main") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("switch", "-c", "code-only") | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $practice "extra.txt"), "Code note.`n")
    Invoke-Git -Repo $practice -GitArgs @("add", "extra.txt") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "add a code note") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("switch", "main") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("merge", "--ff-only", "docs-only") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("merge", "--no-ff", "code-only", "-m", "merge code-only into main") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("rev-parse", "HEAD^1", "HEAD^2") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("log", "--graph", "--oneline", "--decorate", "--all") | Out-Null

    Write-Log "SECTION rebase and revert"
    Invoke-Git -Repo $practice -GitArgs @("switch", "-c", "feature-rebase") | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $practice "feature.txt"), "Feature note.`n")
    Invoke-Git -Repo $practice -GitArgs @("add", "feature.txt") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "add the feature note") | Out-Null
    $beforeRebase = (& git -C $practice rev-parse HEAD).Trim()
    Write-Log "before rebase $beforeRebase"
    Invoke-Git -Repo $practice -GitArgs @("switch", "main") | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $practice "baseline.txt"), "Updated baseline.`n")
    Invoke-Git -Repo $practice -GitArgs @("add", "baseline.txt") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "update the baseline") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("switch", "feature-rebase") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("rebase", "main") | Out-Null
    $afterRebase = (& git -C $practice rev-parse HEAD).Trim()
    Write-Log "after rebase $afterRebase"
    $rebaseChanged = $beforeRebase -ne $afterRebase
    Write-Log "rebase changed identity $rebaseChanged"
    if (-not $rebaseChanged) { throw "rebase did not change the commit identity" }
    Invoke-Git -Repo $practice -GitArgs @("switch", "main") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("merge", "--ff-only", "feature-rebase") | Out-Null
    $badExpiry = [System.IO.File]::ReadAllText($expiryPath).Replace("current >= expiry", "current > expiry")
    [System.IO.File]::WriteAllText($expiryPath, $badExpiry)
    Invoke-Git -Repo $practice -GitArgs @("add", "expiry.py") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("commit", "-m", "introduce a bad equal-time comparison") | Out-Null
    $badTests = Invoke-Python -Repo $practice -Script "test_expiry.py"
    Write-Log "bad commit test exit $badTests"
    Invoke-Git -Repo $practice -GitArgs @("revert", "--no-edit", "HEAD") | Out-Null
    $revertedTests = Invoke-Python -Repo $practice -Script "test_expiry.py"
    if ($revertedTests -ne 0) { throw "revert did not restore the comparison" }
    Invoke-Git -Repo $practice -GitArgs @("log", "--oneline", "--decorate", "-8") | Out-Null

    Write-Log "SECTION local remote"
    $bare = Join-Path $root "origin.git"
    $seed = Join-Path $root "seed"
    Invoke-Git -Repo $root -GitArgs @("init", "-b", "main", $seed) | Out-Null
    Invoke-Git -Repo $seed -GitArgs @("config", "--local", "user.name", "Lab Learner") | Out-Null
    Invoke-Git -Repo $seed -GitArgs @("config", "--local", "user.email", "learner@example.test") | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $seed "shared.txt"), "shared`n")
    Invoke-Git -Repo $seed -GitArgs @("add", "shared.txt") | Out-Null
    Invoke-Git -Repo $seed -GitArgs @("commit", "-m", "add the shared note") | Out-Null
    Invoke-Git -Repo $root -GitArgs @("init", "--bare", "-b", "main", $bare) | Out-Null
    Invoke-Git -Repo $seed -GitArgs @("remote", "add", "origin", $bare) | Out-Null
    Invoke-Git -Repo $seed -GitArgs @("push", "-u", "origin", "main") | Out-Null
    $cloneA = Join-Path $root "contributor-a"
    $cloneB = Join-Path $root "contributor-b"
    Invoke-Git -Repo $root -GitArgs @("clone", $bare, $cloneA) | Out-Null
    Invoke-Git -Repo $root -GitArgs @("clone", $bare, $cloneB) | Out-Null
    foreach ($clone in @($cloneA, $cloneB)) {
        Invoke-Git -Repo $clone -GitArgs @("config", "--local", "user.name", "Lab Learner") | Out-Null
        Invoke-Git -Repo $clone -GitArgs @("config", "--local", "user.email", "learner@example.test") | Out-Null
    }
    [System.IO.File]::WriteAllText((Join-Path $cloneA "from-a.txt"), "from A`n")
    Invoke-Git -Repo $cloneA -GitArgs @("add", "from-a.txt") | Out-Null
    Invoke-Git -Repo $cloneA -GitArgs @("commit", "-m", "add contributor A note") | Out-Null
    Invoke-Git -Repo $cloneA -GitArgs @("push", "origin", "main") | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $cloneB "from-b.txt"), "from B`n")
    Invoke-Git -Repo $cloneB -GitArgs @("add", "from-b.txt") | Out-Null
    Invoke-Git -Repo $cloneB -GitArgs @("commit", "-m", "add contributor B note") | Out-Null
    $rejected = Invoke-Git -Repo $cloneB -GitArgs @("push", "origin", "main") -AllowFail
    Write-Log "non-fast-forward push exit $rejected"
    $pushTail = ($lines | Select-Object -Last 12) -join "`n"
    if ($rejected -eq 0 -or ($pushTail -notmatch '\[rejected\]' -and $pushTail -notmatch 'fetch first')) {
        throw "push did not fail as a non-fast-forward rejection (exit $rejected)"
    }
    Invoke-Git -Repo $cloneB -GitArgs @("fetch", "origin") | Out-Null
    Invoke-Git -Repo $cloneB -GitArgs @("branch", "-vv") | Out-Null
    Invoke-Git -Repo $cloneB -GitArgs @("merge", "origin/main", "-m", "merge contributor A into contributor B") | Out-Null
    Invoke-Git -Repo $cloneB -GitArgs @("push", "origin", "main") | Out-Null
    Invoke-Git -Repo $cloneA -GitArgs @("pull", "--ff-only", "origin", "main") | Out-Null
    Invoke-Git -Repo $cloneA -GitArgs @("log", "--oneline", "--decorate") | Out-Null

    Write-Log "SECTION bisect"
    $bisect = Join-Path $root "bisect-repo"
    Invoke-Git -Repo $root -GitArgs @("init", "-b", "main", $bisect) | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("config", "--local", "user.name", "Lab Learner") | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("config", "--local", "user.email", "learner@example.test") | Out-Null
    Copy-Fixture "expiry.py" (Join-Path $bisect "expiry.py")
    Copy-Fixture "test_expiry.py" (Join-Path $bisect "test_expiry.py")
    Invoke-Git -Repo $bisect -GitArgs @("add", "expiry.py", "test_expiry.py") | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("commit", "-m", "add the correct comparison") | Out-Null
    $knownGood = (& git -C $bisect rev-parse HEAD).Trim()
    [System.IO.File]::WriteAllText((Join-Path $bisect "comment.txt"), "still correct`n")
    Invoke-Git -Repo $bisect -GitArgs @("add", "comment.txt") | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("commit", "-m", "add a comment while the comparison stays correct") | Out-Null
    $bisectExpiry = Join-Path $bisect "expiry.py"
    $broken = [System.IO.File]::ReadAllText($bisectExpiry).Replace("current >= expiry", "current > expiry")
    [System.IO.File]::WriteAllText($bisectExpiry, $broken)
    Invoke-Git -Repo $bisect -GitArgs @("add", "expiry.py") | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("commit", "-m", "introduce the equal-time regression") | Out-Null
    $knownBad = (& git -C $bisect rev-parse HEAD).Trim()
    Write-Log "known breaking commit $knownBad"
    [System.IO.File]::WriteAllText((Join-Path $bisect "later.txt"), "later note`n")
    Invoke-Git -Repo $bisect -GitArgs @("add", "later.txt") | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("commit", "-m", "add a note after the regression") | Out-Null
    $emptyDir = Join-Path $root "untestable"
    New-Item -ItemType Directory -Force -Path $emptyDir | Out-Null
    Copy-Fixture "test_expiry.py" (Join-Path $emptyDir "test_expiry.py")
    $skipCode = Invoke-Python -Repo $emptyDir -Script "test_expiry.py"
    Write-Log "untestable directory exit $skipCode"
    if ($skipCode -ne 125) { throw "untestable revision did not exit 125" }
    Invoke-Git -Repo $bisect -GitArgs @("bisect", "start") | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("bisect", "bad", "HEAD") | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("bisect", "good", $knownGood) | Out-Null
    Write-Log "git bisect run python test_expiry.py"
    $previous = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    $bisectOutput = New-Object System.Collections.Generic.List[string]
    & git -C $bisect -c user.name="Lab Learner" -c user.email="learner@example.test" bisect run python test_expiry.py 2>&1 |
        ForEach-Object {
            $text = [string]$_
            $bisectOutput.Add($text)
            Write-Log ("  " + $text)
        }
    $bisectCode = $LASTEXITCODE
    $ErrorActionPreference = $previous
    Write-Log "bisect run exit $bisectCode"
    $found = ""
    foreach ($bisectLine in $bisectOutput) {
        if ($bisectLine -match "([0-9a-f]{40}) is the first bad commit") {
            $found = $Matches[1]
        }
    }
    Write-Log "bisect identified $found"
    $bisectMatched = $found -eq $knownBad
    Write-Log "bisect matched known defect $bisectMatched"
    if (-not $bisectMatched) { throw "bisect identified '$found' instead of the known breaking commit" }
    Invoke-Git -Repo $bisect -GitArgs @("bisect", "reset") | Out-Null
    Invoke-Git -Repo $bisect -GitArgs @("status", "--short") | Out-Null

    Write-Log "SECTION worktree"
    Invoke-Git -Repo $practice -GitArgs @("switch", "main") | Out-Null
    $primaryBefore = (& git -C $practice status --short)
    $inspect = Join-Path $root "inspect-old"
    Invoke-Git -Repo $practice -GitArgs @("worktree", "add", "--detach", $inspect, "HEAD~2") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("status", "--short") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("worktree", "list") | Out-Null
    Invoke-Git -Repo $inspect -GitArgs @("rev-parse", "--short", "HEAD") | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("worktree", "remove", $inspect) | Out-Null
    Invoke-Git -Repo $practice -GitArgs @("worktree", "list") | Out-Null
    $primaryAfter = (& git -C $practice status --short)
    Write-Log ("primary status unchanged " + (($primaryBefore -join "`n") -eq ($primaryAfter -join "`n")))

    Write-Log "SECTION cleanup"
    Write-Log "temporary directory removed after this script"
}
finally {
    if (Test-Path $root) {
        Remove-Item -LiteralPath $root -Recurse -Force
    }
    $evidence = Join-Path $evidenceDir "last-run.txt"
    [System.IO.File]::WriteAllLines($evidence, $lines)
    Write-Output "EVIDENCE_WRITTEN"
}
