"""Run the real watcher with simulated REST, curl and tunnel IPC boundaries."""

import base64
import json
from pathlib import Path
import shutil
import subprocess
import time
import unittest


PS = shutil.which("powershell.exe")
SCRIPT = Path(__file__).with_name("Watch-ZitiJit.ps1")


@unittest.skipUnless(PS, "Windows PowerShell is required")
class WatchTests(unittest.TestCase):
    def run_watcher(self, identity="Alice", both_active=False, fail_refresh=False):
        setup = r'''
$global:events = @()
$global:observations = @()
$global:cycle = 0
$global:grantIds = @('p1', 'p1', 'p2')
function Get-Command { return [pscustomobject]@{ Source = 'Fake-Ziti' } }
function Fake-Ziti {
    param([string]$FileName, [string]$Arguments)
    if ($Arguments -eq 'tunnel_status') {
        $activeAlice = $testIdentity -eq 'Alice'
        $activeBob = $testIdentity -eq 'Bob' -or $bothActive
        $data = @{ Identities = @(
            @{ Name='alice-lab'; Active=$activeAlice; Identifier='alice-test-id' },
            @{ Name='bob-lab'; Active=$activeBob; Identifier='bob-test-id' }
        ) }
        return [pscustomobject]@{ Success=$true; Data=($data | ConvertTo-Json -Depth 6 -Compress) }
    }
    if ($Arguments -match '^refresh -i "([^"]+)"$') {
        $global:events += "refresh:$($Matches[1])"
        if ($failRefresh) { throw 'Simulated IPC failure' }
        return [pscustomobject]@{ Success=$true }
    }
    throw 'Unexpected IPC command'
}
function Invoke-RestMethod {
    param($Uri, $Method, $ContentType, $Headers, $Body, $TimeoutSec)
    if ($Uri.EndsWith('/api/state')) {
        return [pscustomobject]@{
            token='test-token'; state='active'; grantId=$global:grantIds[$global:cycle]
        }
    }
    $global:observations += ($Body | ConvertFrom-Json)
    return @{ ok=$true }
}
function curl.exe {
    $global:LASTEXITCODE = 0
    $global:events += 'probe'
    return '200'
}
function Start-Sleep {
    param($Seconds)
    $global:cycle++
    if ($global:cycle -ge 3) { throw 'WATCH_FIXTURE_DONE' }
}
'''
        flags = (f"$testIdentity='{identity}'\n"
                 f"$bothActive=${str(both_active).lower()}\n"
                 f"$failRefresh=${str(fail_refresh).lower()}\n")
        script = SCRIPT.read_text(encoding="utf-8-sig")
        # Substitute only the native IPC boundary; execute the watcher logic unchanged.
        script = script.replace("Invoke-ZitiCommand -FileName $tunnel", "Fake-Ziti -FileName $tunnel")
        code = flags + setup + "\ntry { & {\n" + script
        code += "\n} -Identity $testIdentity -Watch -Record } catch {\n"
        code += "if ($_.Exception.Message -ne 'WATCH_FIXTURE_DONE') { throw }\n}\n"
        code += "'WATCH_RESULT:' + (@{ events=$global:events; observations=$global:observations } | ConvertTo-Json -Depth 8 -Compress)\n"
        encoded = base64.b64encode(code.encode("utf-16-le")).decode()
        result = subprocess.run([PS, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
                                capture_output=True, text=True, errors="replace", timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        line = next(line for line in result.stdout.splitlines() if line.startswith("WATCH_RESULT:"))
        return json.loads(line.removeprefix("WATCH_RESULT:"))

    def test_refreshes_once_per_grant_before_probing(self):
        result = self.run_watcher()
        refreshes = [e for e in result["events"] if e.startswith("refresh:")]
        self.assertEqual(refreshes, ["refresh:alice-test-id", "refresh:alice-test-id"])
        self.assertEqual(result["events"][0], "refresh:alice-test-id")
        self.assertEqual(len(result["observations"]), 6)

    def test_observations_keep_the_grant_id_they_were_measured_under(self):
        result = self.run_watcher()
        self.assertEqual([o.get("grantId") for o in result["observations"]],
                         ["p1", "p1", "p1", "p1", "p2", "p2"])

    def test_bob_does_not_refresh_alice(self):
        result = self.run_watcher(identity="Bob")
        self.assertFalse(any(e.startswith("refresh:") for e in result["events"]))
        self.assertEqual(len(result["observations"]), 6)

    def test_both_identities_active_does_not_refresh(self):
        result = self.run_watcher(both_active=True)
        self.assertFalse(any(e.startswith("refresh:") for e in result["events"]))
        self.assertEqual(len(result["observations"]), 6)

    def test_refresh_failure_still_runs_and_records_http_probes(self):
        result = self.run_watcher(fail_refresh=True)
        self.assertEqual(result["events"].count("probe"), 6)
        self.assertEqual(len(result["observations"]), 6)

    def test_unresponsive_native_ipc_is_stopped_within_timeout(self):
        # Use a sleeping native child instead of a real Ziti pipe.
        path = str(SCRIPT.resolve()).replace("'", "''")
        code = f"""
$ast = [System.Management.Automation.Language.Parser]::ParseFile('{path}', [ref]$null, [ref]$null)
$function = $ast.Find({{ param($node) $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -eq 'Invoke-ZitiCommand' }}, $true)
if (-not $function) {{ throw 'Missing bounded IPC invocation' }}
Invoke-Expression $function.Extent.Text
try {{
    $null = Invoke-ZitiCommand -FileName '{PS}' -Arguments '-NoProfile -NonInteractive -Command Start-Sleep -Seconds 30'
    throw 'Expected IPC timeout'
}} catch {{
    if ($_.Exception.Message -ne 'Ziti IPC timed out.') {{ throw }}
    'IPC_TIMEOUT_CONFIRMED'
}}
"""
        encoded = base64.b64encode(code.encode("utf-16-le")).decode()
        started = time.monotonic()
        result = subprocess.run([PS, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("IPC_TIMEOUT_CONFIRMED", result.stdout)
        self.assertLess(time.monotonic() - started, 8)


if __name__ == "__main__":
    unittest.main()
