# MX read-only local Git preflight collector
# Compatible with Windows PowerShell 5.1+ and PowerShell 7.
# This script performs read-only Git queries and writes evidence OUTSIDE the repository.
# It does not fetch, pull, checkout, reset, clean, commit, push, or modify repository files.

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$RepoPath,

    [string]$ExpectedBranch = "fix/mxbc-canonical-contract-reconciliation-p0-010",

    [string]$ExpectedHead = "",

    [string]$OutputDirectory = (Join-Path ([Environment]::GetFolderPath("MyDocuments")) "MX-Evidence")
)

$ErrorActionPreference = "Stop"

function Invoke-GitReadOnly {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$GitArgs
    )

    $outputLines = & git -C $script:ResolvedRepoPath @GitArgs 2>&1
    $exitCode = $LASTEXITCODE
    $outputText = ($outputLines | ForEach-Object { [string]$_ }) -join "`n"

    # Never preserve credentials accidentally embedded in a remote URL.
    $outputText = $outputText -replace '(?i)(https?://)[^/@\s]+@', '$1[REDACTED]@'
    $outputText = $outputText -replace '(?i)([?&](token|access_token|auth|password)=)[^&\s]+', '$1[REDACTED]'
    $outputText = $outputText -replace '(?i)github_pat_[A-Za-z0-9_]+', '[REDACTED_TOKEN]'
    $outputText = $outputText -replace '(?i)gh[pousr]_[A-Za-z0-9_]+', '[REDACTED_TOKEN]'

    return [ordered]@{
        command   = "git " + ($GitArgs -join " ")
        exit_code = $exitCode
        output    = $outputText
    }
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git executable was not found in PATH."
}
if (-not (Test-Path -LiteralPath $RepoPath -PathType Container)) {
    throw "Repository path does not exist: $RepoPath"
}

$ResolvedRepoPath = (Resolve-Path -LiteralPath $RepoPath).Path
$repoRootResult = Invoke-GitReadOnly -GitArgs @("rev-parse", "--show-toplevel")
if ($repoRootResult.exit_code -ne 0) {
    throw "The supplied directory is not a valid Git working tree."
}
$GitRoot = $repoRootResult.output.Trim()
if (-not $GitRoot) {
    throw "Git did not return a repository root."
}

$checks = [ordered]@{}
$checks["repository_root"] = $repoRootResult
$checks["status_short"] = Invoke-GitReadOnly -GitArgs @("status", "--short")
$checks["status_porcelain_v1"] = Invoke-GitReadOnly -GitArgs @("status", "--porcelain=v1", "--untracked-files=all")
$checks["branch"] = Invoke-GitReadOnly -GitArgs @("branch", "--show-current")
$checks["head"] = Invoke-GitReadOnly -GitArgs @("rev-parse", "HEAD")
$checks["diff_stat"] = Invoke-GitReadOnly -GitArgs @("diff", "--stat")
$checks["cached_diff_stat"] = Invoke-GitReadOnly -GitArgs @("diff", "--cached", "--stat")
$checks["diff_names"] = Invoke-GitReadOnly -GitArgs @("diff", "--name-only")
$checks["cached_diff_names"] = Invoke-GitReadOnly -GitArgs @("diff", "--cached", "--name-only")
$checks["latest_commit"] = Invoke-GitReadOnly -GitArgs @("log", "-1", "--oneline", "--decorate")
$checks["remotes_redacted"] = Invoke-GitReadOnly -GitArgs @("remote", "-v")

$actualBranch = $checks["branch"].output.Trim()
$actualHead = $checks["head"].output.Trim()
$statusText = $checks["status_porcelain_v1"].output
$workingTreeClean = ($checks["status_porcelain_v1"].exit_code -eq 0 -and [string]::IsNullOrWhiteSpace($statusText))
$branchMatches = ($checks["branch"].exit_code -eq 0 -and $actualBranch -eq $ExpectedBranch)
$headMatches = $true
if ($ExpectedHead) {
    $headMatches = ($checks["head"].exit_code -eq 0 -and $actualHead -eq $ExpectedHead)
}

$allGitCommandsPassed = @($checks.Values | Where-Object { $_.exit_code -ne 0 }).Count -eq 0
$overall = if ($allGitCommandsPassed -and $workingTreeClean -and $branchMatches -and $headMatches) { "PASS" } else { "BLOCKED" }

$report = [ordered]@{
    schema_version = "1.0"
    collector = "MX read-only local Git preflight"
    timestamp_utc = (Get-Date).ToUniversalTime().ToString("o")
    computer_name = $env:COMPUTERNAME
    repository_root = $GitRoot
    expected_branch = $ExpectedBranch
    actual_branch = $actualBranch
    expected_head = $ExpectedHead
    actual_head = $actualHead
    working_tree_clean = $workingTreeClean
    branch_matches = $branchMatches
    head_matches = $headMatches
    all_git_commands_passed = $allGitCommandsPassed
    overall_status = $overall
    checks = $checks
    safety = [ordered]@{
        git_mutations_performed = $false
        fetch_or_network_operations_performed = $false
        repository_files_modified = $false
        credentials_redacted_from_remote_output = $true
    }
}

New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$stamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$jsonPath = Join-Path $OutputDirectory "mx-local-preflight-$stamp.json"
$txtPath = Join-Path $OutputDirectory "mx-local-preflight-$stamp.txt"

$json = $report | ConvertTo-Json -Depth 10
[System.IO.File]::WriteAllText($jsonPath, $json, [System.Text.UTF8Encoding]::new($false))

$summary = @(
    "MX READ-ONLY LOCAL PREFLIGHT"
    "Timestamp UTC: $($report.timestamp_utc)"
    "Repository: $GitRoot"
    "Expected branch: $ExpectedBranch"
    "Actual branch: $actualBranch"
    "Expected HEAD: $ExpectedHead"
    "Actual HEAD: $actualHead"
    "Working tree clean: $workingTreeClean"
    "Branch matches: $branchMatches"
    "HEAD matches: $headMatches"
    "Overall: $overall"
    ""
    "RAW CHECK OUTPUTS"
)
foreach ($entry in $checks.GetEnumerator()) {
    $summary += ""
    $summary += "[$($entry.Key)] $($entry.Value.command) (exit=$($entry.Value.exit_code))"
    $summary += $entry.Value.output
}
[System.IO.File]::WriteAllText($txtPath, ($summary -join "`r`n"), [System.Text.UTF8Encoding]::new($false))

$jsonHash = (Get-FileHash -LiteralPath $jsonPath -Algorithm SHA256).Hash.ToLowerInvariant()
$txtHash = (Get-FileHash -LiteralPath $txtPath -Algorithm SHA256).Hash.ToLowerInvariant()

[pscustomobject]@{
    Status = $overall
    Repository = $GitRoot
    Branch = $actualBranch
    HEAD = $actualHead
    WorkingTreeClean = $workingTreeClean
    BranchMatches = $branchMatches
    HeadMatches = $headMatches
    JsonEvidence = $jsonPath
    JsonSHA256 = $jsonHash
    TextEvidence = $txtPath
    TextSHA256 = $txtHash
} | Format-List

if ($overall -ne "PASS") {
    Write-Warning "Preflight did not pass. Do not modify, reset, checkout, or clean this repository. Review the evidence first."
    exit 2
}
