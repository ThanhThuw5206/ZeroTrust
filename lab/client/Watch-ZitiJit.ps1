param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('Alice', 'Bob')]
    [string]$Identity,
    [switch]$Watch,
    [switch]$Record
)

$ErrorActionPreference = 'Stop'
$dashboard = 'http://127.0.0.1:8787'
$lastRefreshGrant = $null
$urls = [ordered]@{
    portal = 'http://portal.ziti.internal/'
    ops    = 'http://ops.ziti.internal/'
}

Write-Host "Probe labels are operator supplied. Verify only $Identity is active in Ziti Desktop Edge."
if ($Watch) { Write-Host 'Press Ctrl+C before switching identities.' }

function Invoke-ZitiCommand {
    param([string]$FileName, [string]$Arguments)
    $start = New-Object System.Diagnostics.ProcessStartInfo
    $start.FileName = $FileName
    $start.Arguments = $Arguments
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $start.RedirectStandardOutput = $true
    $start.RedirectStandardError = $true
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $start
    try {
        if (-not $process.Start()) { throw 'Ziti IPC could not start.' }
        $stdout = $process.StandardOutput.ReadToEndAsync()
        $stderr = $process.StandardError.ReadToEndAsync()
        if (-not $process.WaitForExit(2000)) {
            try { $process.Kill() } catch { }
            $null = $process.WaitForExit(500)
            throw 'Ziti IPC timed out.'
        }
        if ($process.ExitCode -ne 0) { throw 'Ziti IPC failed.' }
        if (-not $stdout.Wait(500)) { throw 'Ziti IPC timed out.' }
        $result = $stdout.Result | ConvertFrom-Json
        if (-not $result.Success) { throw 'Ziti IPC failed.' }
        return $result
    }
    finally { $process.Dispose() }
}

do {
    $headers = $null
    $grantId = $null
    if ($Record) {
        try {
            $state = Invoke-RestMethod -Uri "$dashboard/api/state" -TimeoutSec 5
            $headers = @{ 'X-Demo-Token' = $state.token }
            $grantId = $state.grantId
        }
        catch {
            Write-Warning 'Dashboard unavailable. HTTP probes will still run.'
        }
    }

    if ($headers -and $Identity -eq 'Alice' -and $state.state -eq 'active' -and
        $grantId -and $grantId -ne $lastRefreshGrant) {
        $lastRefreshGrant = $grantId
        try {
            $command = Get-Command ziti-edge-tunnel.exe -CommandType Application -ErrorAction SilentlyContinue
            $tunnel = if ($command) { $command.Source } else {
                Join-Path ${env:ProgramFiles(x86)} 'NetFoundry Inc\Ziti Desktop Edge\ziti-edge-tunnel.exe'
            }
            $status = Invoke-ZitiCommand -FileName $tunnel -Arguments 'tunnel_status'
            $data = $status.Data
            if ($data -is [string]) { $data = $data | ConvertFrom-Json }
            $active = @($data.Identities | Where-Object { $_.Active })
            if ($active.Count -ne 1 -or $active[0].Name -ne 'alice-lab') {
                throw 'Alice must be the only active identity.'
            }
            $identifier = [string]$active[0].Identifier
            if (-not $identifier -or $identifier -match '["\r\n]' -or $identifier.EndsWith('\')) {
                throw 'Invalid identity identifier.'
            }
            $null = Invoke-ZitiCommand -FileName $tunnel -Arguments ('refresh -i "' + $identifier + '"')
            Write-Host 'Alice service refresh requested.'
        }
        catch {
            Write-Warning 'Could not refresh Alice services. Check that only Alice is active; normal updates and HTTP probes will continue.'
        }
    }

    foreach ($entry in $urls.GetEnumerator()) {
        $code = & curl.exe --noproxy '*' --max-time 3 --silent --output NUL --write-out '%{http_code}' $entry.Value
        $curlExit = $LASTEXITCODE
        $result = @{
            identity = $Identity
            service  = $entry.Key
            code     = [int]$code
            exitCode = [int]$curlExit
            grantId  = $grantId
        }
        $result + @{ time = (Get-Date -Format o) } | ConvertTo-Json -Compress

        if ($headers) {
            try {
                $request = @{
                    Uri = "$dashboard/api/observe"
                    Method = 'Post'
                    ContentType = 'application/json'
                    Headers = $headers
                    Body = ($result | ConvertTo-Json -Compress)
                    TimeoutSec = 5
                }
                $null = Invoke-RestMethod @request
            }
            catch {
                Write-Warning 'Dashboard did not receive this probe.'
            }
        }
    }
    if ($Watch) { Start-Sleep -Seconds 2 }
} while ($Watch)
