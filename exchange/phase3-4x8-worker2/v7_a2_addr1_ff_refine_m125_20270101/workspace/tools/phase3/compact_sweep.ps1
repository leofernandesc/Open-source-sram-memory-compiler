param(
    [Parameter(Mandatory)][ValidateSet('Check','Run','Start','Collect','Status','Replay')][string]$Action,
    [string]$Case,
    [string]$Batch = 'build/phase3/compact_sweep_004'
)

$ErrorActionPreference = 'Stop'
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$batchPath = (Resolve-Path -LiteralPath (Join-Path $project $Batch)).Path
$caseRoot = Join-Path $project 'build/phase3'
if (-not $batchPath.StartsWith((Resolve-Path $caseRoot).Path + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Use a prepared batch below build/phase3.'
}
$batchInDocker = '/work/' + $batchPath.Substring($project.Length + 1).Replace('\','/')
$manifest = Get-Content -Raw -LiteralPath (Join-Path $batchPath 'manifest.json') | ConvertFrom-Json
$image = $manifest.image
$mount = "type=bind,source=$project,target=/work"

function Invoke-Docker {
    & docker @args
    if ($LASTEXITCODE -ne 0) { throw "Docker exit $LASTEXITCODE." }
}

function Invoke-Offline([string]$command) {
    $options = @()
    if ($Case) { $options = @('--case', $Case) }
    Invoke-Docker run --rm --pull never --network none --mount $mount -w /work --entrypoint python3 $image -B tools/phase3/compact_sweep.py $command $batchInDocker @options
}

if ($Action -eq 'Replay') { Invoke-Offline replay; return }
if ($Case -notmatch '^(TT|SS|FF)-(25|50|100)ps-(5|10|20)ff$' -or -not $manifest.cases.PSObject.Properties[$Case]) {
    throw 'Specify a case listed in manifest.json.'
}
$corner = $manifest.cases.$Case.corner
$run = Join-Path $batchPath "$Case/$corner"
$prefix = (Split-Path -Leaf $batchPath).Replace('_','-').ToLowerInvariant()
$container = "$prefix-$Case".ToLowerInvariant()
$collectAfterStart = $Action -eq 'Run'
if ($collectAfterStart) { $Action = 'Start' }

function Complete-Case {
    $active = @(Invoke-Docker ps --filter "name=^/$container$" --format '{{.Names}}')
    if ($active.Count) { Invoke-Docker wait $container | Out-Null }
    if (-not (Test-Path -LiteralPath (Join-Path $run 'simulation.json'))) {
        throw 'No simulator receipt. Preserve the interrupted directory and start a new attempt.'
    }
    Invoke-Offline analyze
}

switch ($Action) {
    'Check' { Invoke-Offline check }
    'Start' {
        $gate = [Threading.Mutex]::new($false, 'Local\Sram4x8CompactSweepWorkerSlots')
        if (-not $gate.WaitOne(0)) { $gate.Dispose(); throw 'Another worker launch is in progress.' }
        try {
            $names = @(Invoke-Docker ps -a --filter "name=^/$container$" --format '{{.Names}}')
            if ($names.Count) { throw "Container $container already exists. Use Status or Collect." }
            $active = @(Invoke-Docker ps --filter 'label=sram.campaign=compact-sweep' --format '{{.Names}}')
            if ($active.Count -ge 2) { throw 'Both worker slots are occupied.' }
            $occupied = @($active | ForEach-Object { Invoke-Docker inspect --format '{{.HostConfig.CpusetCpus}}' $_ })
            $cpu = @(0,4 | Where-Object { "$_" -notin $occupied })[0]
            if ((Get-PSDrive -Name ([IO.Path]::GetPathRoot($project).Substring(0,1))).Free -lt 24GB) {
                throw 'Reserve 24 GiB on the Windows volume before launching a worker.'
            }
            $existing = @('attempt.json','simulation.json','waveform.dat','receipt.json') |
                Where-Object { Test-Path -LiteralPath (Join-Path $run $_) }
            if ($existing) { throw 'Evidence already exists. Collect it or prepare another attempt.' }
            Invoke-Offline check
            $options = @('run','-d','--pull','never','--init','--network','none','--cpus','1',
                         '--cpuset-cpus',"$cpu",'--memory','3g',
                         '--memory-swap','3584m','--name',$container,'--label','sram.campaign=compact-sweep',
                         '--mount',$mount,'-w','/work','--entrypoint','python3',$image,'-B',
                         'tools/strongarm_nominal/monitor.py',"$batchInDocker/$Case/$corner")
            Invoke-Docker @options
        } finally { $gate.ReleaseMutex(); $gate.Dispose() }
    }
    'Status' {
        Invoke-Docker ps -a --filter "name=^/$container$" --format '{{.Names}} {{.Status}}'
        $progress = Join-Path $run 'progress.jsonl'
        if (Test-Path -LiteralPath $progress) { Get-Content -LiteralPath $progress -Tail 1 }
    }
    'Collect' { Complete-Case }
}
if ($collectAfterStart) { Complete-Case }
