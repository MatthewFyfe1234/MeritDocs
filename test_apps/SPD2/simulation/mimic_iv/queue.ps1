# Runs tests At at a time (a MIMIC run holds about 1.8 GB), starting the next as one finishes. A task is a prospecting
# task's name (simulation.prospecting <task>), or a module, with any arguments ("simulation.coupled levy pooled").
# Each one's progress goes to data/mimic-iv/prospectingclaude/<task>.err; this prints a line as each starts and ends.
param([int]$At = 2, [int[]]$Also = @(), [string[]]$Tasks = @())
Set-Location (Split-Path $PSScriptRoot -Parent | Split-Path -Parent)
$running = @{}
foreach ($p in $Also) { $running["already running ($p)"] = Get-Process -Id $p }   # tasks started before, counted
$queue = [System.Collections.Queue]::new($Tasks)
while ($queue.Count -or $running.Count) {
    foreach ($t in @($running.Keys)) {
        if ($running[$t].HasExited) {
            $p = $running[$t]
            "done $t (exit $($p.ExitCode), $([math]::Round(((Get-Date) - $p.StartTime).TotalMinutes, 1)) min)"
            $running.Remove($t)
        }
    }
    while ($queue.Count -and $running.Count -lt $At) {
        $t = $queue.Dequeue()
        $command = if ($t.StartsWith("simulation.")) { "-m $t" } else { "-m simulation.prospecting $t" }
        $log = "data/mimic-iv/prospectingclaude/" + ($t -replace '[^A-Za-z0-9-]+', '_') + ".err"
        $running[$t] = Start-Process py -ArgumentList $command -NoNewWindow -PassThru -RedirectStandardError $log
        $null = $running[$t].Handle                      # held, so the exit code is kept once it ends
        "start $t"
    }
    Start-Sleep 10
}
"all done"
