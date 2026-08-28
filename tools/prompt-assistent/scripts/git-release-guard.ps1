[CmdletBinding()]
param(
    [ValidateSet("Candidate", "Staged", "Tracked")]
    [string]$Mode = "Candidate",

    [ValidatePattern("^[A-Za-z0-9._-]+$")]
    [string]$Action = "manual-preflight"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ExpectedRoot = (Split-Path -Parent $PSScriptRoot)
$ExpectedRoot = (Resolve-Path -LiteralPath $ExpectedRoot).Path
$GitSafeRoot = $ExpectedRoot.Replace("\", "/")
$ReportDirectory = Join-Path $ExpectedRoot "reports\version-control\runs"
$Timestamp = [DateTimeOffset]::Now
$ReportPath = Join-Path $ReportDirectory ("{0}-{1}-{2}.md" -f $Timestamp.ToString("yyyyMMdd-HHmmss-fff"), $Action, $Mode.ToLowerInvariant())

$Findings = [System.Collections.Generic.List[object]]::new()
$ScannedFiles = [System.Collections.Generic.List[string]]::new()
$Result = "PASS"
$FailureCategory = $null
$Branch = "unknown"
$Head = "unborn"

function Invoke-ProjectGit {
    param(
        [Parameter(Mandatory)]
        [string[]]$Arguments,
        [switch]$AllowFailure
    )

    $PreviousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        $Output = & git -c "safe.directory=$GitSafeRoot" @Arguments 2>&1
        $ExitCode = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $PreviousErrorActionPreference
    }
    if (-not $AllowFailure -and $ExitCode -ne 0) {
        throw "git-command-failed"
    }

    [pscustomobject]@{
        ExitCode = $ExitCode
        Output = @($Output | ForEach-Object { $_.ToString() })
    }
}

function Add-Finding {
    param(
        [Parameter(Mandatory)][string]$Path,
        [Parameter(Mandatory)][string]$Detector
    )

    $Findings.Add([pscustomobject]@{ Path = $Path; Detector = $Detector })
}

function Test-SensitiveName {
    param([Parameter(Mandatory)][string]$RelativePath)

    $Normalized = $RelativePath.Replace("\", "/").ToLowerInvariant()
    $Leaf = [System.IO.Path]::GetFileName($Normalized)
    $Extension = [System.IO.Path]::GetExtension($Leaf)

    if ($Leaf -eq ".env" -or ($Leaf.StartsWith(".env.") -and -not $Leaf.EndsWith(".example"))) {
        return "sensitive-env-name"
    }

    if ($Leaf -in @(".envrc", ".npmrc", ".pypirc", ".netrc", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519")) {
        return "sensitive-config-name"
    }

    if ($Extension -in @(".key", ".pem", ".p12", ".pfx", ".jks", ".keystore", ".kdbx", ".ovpn", ".secret")) {
        return "sensitive-extension"
    }

    if ($Normalized -match "(^|/)(credentials?|service[-_]?account|client[-_]?secret|auth[-_]?token)([^/]*)\.json$") {
        return "sensitive-credential-name"
    }

    if ($Normalized -match "(^|/)\.ssh(/|$)") {
        return "sensitive-ssh-path"
    }

    return $null
}

$SecretPatterns = @(
    @{ Id = "private-key"; Pattern = "-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----" },
    @{ Id = "github-token"; Pattern = "(?<![A-Za-z0-9])gh[pousr]_[A-Za-z0-9_]{30,}" },
    @{ Id = "openai-key"; Pattern = "(?<![A-Za-z0-9])sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}" },
    @{ Id = "google-api-key"; Pattern = "(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{35}" },
    @{ Id = "aws-access-key"; Pattern = "(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])" },
    @{ Id = "slack-token"; Pattern = "(?<![A-Za-z0-9])xox[baprs]-[A-Za-z0-9-]{20,}" },
    @{ Id = "stripe-live-key"; Pattern = "(?<![A-Za-z0-9])(?:sk|rk)_live_[A-Za-z0-9]{16,}" },
    @{ Id = "authenticated-url"; Pattern = "(?i)https?://[^\s/:]+:[^\s/@]+@" },
    @{ Id = "generic-secret-assignment"; Pattern = '(?i)(?:api[_-]?key|access[_-]?token|auth[_-]?token|password|client[_-]?secret)\s*[:=]\s*[''"]?[A-Za-z0-9_./+=-]{16,}' }
)

Push-Location $ExpectedRoot
try {
    $RootResult = Invoke-ProjectGit -Arguments @("rev-parse", "--show-toplevel")
    $ActualRoot = (Resolve-Path -LiteralPath $RootResult.Output[0]).Path
    if (-not $ActualRoot.Equals($ExpectedRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "unexpected-repository-root"
    }

    $BranchResult = Invoke-ProjectGit -Arguments @("symbolic-ref", "--quiet", "--short", "HEAD") -AllowFailure
    if ($BranchResult.ExitCode -eq 0 -and $BranchResult.Output.Count -gt 0) {
        $Branch = $BranchResult.Output[0]
    }

    $HeadResult = Invoke-ProjectGit -Arguments @("rev-parse", "--verify", "HEAD") -AllowFailure
    if ($HeadResult.ExitCode -eq 0 -and $HeadResult.Output.Count -gt 0) {
        $Head = $HeadResult.Output[0]
    }

    $FileResult = switch ($Mode) {
        "Candidate" { Invoke-ProjectGit -Arguments @("ls-files", "--cached", "--others", "--exclude-standard") }
        "Staged" { Invoke-ProjectGit -Arguments @("diff", "--cached", "--name-only", "--diff-filter=ACMR") }
        "Tracked" { Invoke-ProjectGit -Arguments @("ls-files") }
    }

    $RelativeFiles = @($FileResult.Output | Where-Object { $_ } | Sort-Object -Unique)
    foreach ($RelativePath in $RelativeFiles) {
        $NameFinding = Test-SensitiveName -RelativePath $RelativePath
        if ($NameFinding) {
            Add-Finding -Path $RelativePath -Detector $NameFinding
            continue
        }

        $AbsolutePath = Join-Path $ExpectedRoot $RelativePath
        if (-not (Test-Path -LiteralPath $AbsolutePath -PathType Leaf)) {
            continue
        }

        $FileInfo = Get-Item -LiteralPath $AbsolutePath
        if ($FileInfo.Length -gt 5MB) {
            Add-Finding -Path $RelativePath -Detector "file-over-5mb-requires-review"
            continue
        }

        $Bytes = [System.IO.File]::ReadAllBytes($AbsolutePath)
        if ($Bytes -contains 0) {
            $ScannedFiles.Add($RelativePath)
            continue
        }

        $Text = [System.Text.Encoding]::UTF8.GetString($Bytes)
        foreach ($SecretPattern in $SecretPatterns) {
            if ([System.Text.RegularExpressions.Regex]::IsMatch($Text, $SecretPattern.Pattern)) {
                Add-Finding -Path $RelativePath -Detector $SecretPattern.Id
            }
        }
        $ScannedFiles.Add($RelativePath)
    }

    if ($Mode -eq "Staged") {
        $DiffCheck = Invoke-ProjectGit -Arguments @("diff", "--cached", "--check") -AllowFailure
        if ($DiffCheck.ExitCode -ne 0) {
            Add-Finding -Path "<staged-diff>" -Detector "git-diff-check"
        }
    }

    if ($Findings.Count -gt 0) {
        $Result = "BLOCK"
    }
}
catch {
    $Result = "BLOCK"
    $FailureCategory = $_.Exception.Message
}
finally {
    New-Item -ItemType Directory -Path $ReportDirectory -Force | Out-Null

    $ReportLines = [System.Collections.Generic.List[string]]::new()
    $ReportLines.Add("# Git release guard")
    $ReportLines.Add("")
    $ReportLines.Add("- Timestamp: $($Timestamp.ToString('o'))")
    $ReportLines.Add("- Action: $Action")
    $ReportLines.Add("- Mode: $Mode")
    $ReportLines.Add("- Result: $Result")
    $ReportLines.Add("- Branch: $Branch")
    $ReportLines.Add("- HEAD: $Head")
    $ReportLines.Add("- Files inspected: $($ScannedFiles.Count)")
    $ReportLines.Add("- Findings: $($Findings.Count)")
    if ($FailureCategory) {
        $ReportLines.Add("- Failure category: $FailureCategory")
    }

    if ($Findings.Count -gt 0) {
        $ReportLines.Add("")
        $ReportLines.Add("## Blocking findings")
        foreach ($Finding in $Findings) {
            $ReportLines.Add("- $($Finding.Path): $($Finding.Detector)")
        }
    }

    $ReportLines.Add("")
    $ReportLines.Add("Values and matching content are intentionally omitted.")
    Set-Content -LiteralPath $ReportPath -Value $ReportLines -Encoding utf8
    Pop-Location
}

Write-Output "RESULT=$Result"
Write-Output "REPORT=$ReportPath"
Write-Output "FILES_INSPECTED=$($ScannedFiles.Count)"
Write-Output "FINDINGS=$($Findings.Count)"

if ($Result -ne "PASS") {
    exit 1
}
