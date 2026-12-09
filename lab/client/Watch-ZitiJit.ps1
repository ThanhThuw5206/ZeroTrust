param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('Alice', 'Bob')]
    [string]$Identity,
    [switch]$Watch,
    [switch]$Record
)

$ErrorActionPreference = 'Stop'
$dashboard = 'http://127.0.0.1:8787'
$urls = [ordered]@{
    portal = 'http://portal.ziti.internal/'
    ops    = 'http://ops.ziti.internal/'
}

Write-Host "Verify only $Identity is active in Ziti Desktop Edge. This script cannot verify the identity."
if ($Watch) { Write-Host 'Press Ctrl+C before switching identities.' }

do {
    $headers = $null
    if ($Record) {
        try {
            $state = Invoke-RestMethod -Uri "$dashboard/api/state" -TimeoutSec 5
            $headers = @{ 'X-Demo-Token' = $state.token }
        }
        catch {
            Write-Warning 'Dashboard unavailable. HTTP probes will still run.'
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
