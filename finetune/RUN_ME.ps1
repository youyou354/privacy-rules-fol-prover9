<#
  Fine-tuning run for a laptop with an NVIDIA GPU (6 GB is enough for the 1.5B and the 3B model).

  Open the Anaconda PowerShell Prompt, activate the environment, go to the project folder, then:

      conda activate selfrag
      Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
      .\finetune\RUN_ME.ps1 -UseActivePython -Smoke                 # 10 minutes: does everything work, how fast is it?
      .\finetune\RUN_ME.ps1 -UseActivePython -Models 1.5b -Push     # the 1.5B model: train, test, push the results
      .\finetune\RUN_ME.ps1 -UseActivePython -Push                  # the 1.5B, then the 3B model

  -UseActivePython  use the Python of the active conda environment (selfrag already has PyTorch with CUDA,
                    transformers and bitsandbytes). Only the packages that are missing are added (peft, pyprover9):
                    the lists before and after are in finetune\logs\env_before.txt and env_after.txt.
                    Without this switch the script makes its own environment, finetune\.venv (downloads 3 GB).
  -Push             after each model: commit the results on the branch gpu-results and push it (needs write access).
  -Smoke            only a short test run.

  It can be run again: steps that are finished are skipped. Plug the laptop in, choose the high performance
  power plan, close the other programs that use the GPU (also the IR2 demo server).
  Nothing is sent anywhere except the downloads of packages and models and, with -Push, the git push.
  The results are also packed in finetune_results_*.zip, in case the push does not work.
#>
param(
    [string]$Models = "1.5b,3b",
    [switch]$Smoke,
    [switch]$UseActivePython,
    [switch]$Push,
    [int]$MaxMinutes15 = 75,
    [int]$MaxMinutes3 = 150,
    [int]$MinFreeGB = 8
)

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:HF_HUB_DISABLE_XET = "1"          # the Xet downloader failed on a previous machine
$logDir = "finetune\logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$runLog = "$logDir\run_log.txt"

function Say([string]$text) {
    $line = "[{0}] {1}" -f (Get-Date -Format "HH:mm:ss"), $text
    Write-Host $line -ForegroundColor Cyan
    Add-Content -Path $runLog -Value $line
}

function Stop-Here([string]$text) {
    Say "STOP: $text"
    exit 1
}

# Runs Python; the output is shown and kept in a log file.
function Invoke-Py([string]$log, [string[]]$pyArgs) {
    $ErrorActionPreference = "Continue"
    & $script:py @pyArgs 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath $log -Append
    if ($LASTEXITCODE -ne 0) { Stop-Here "a command failed (exit code $LASTEXITCODE), see $log" }
}

function Get-PyText([string]$code) {
    $ErrorActionPreference = "Continue"
    $out = & $script:py -c $code 2>$null
    return ($out | Select-Object -Last 1)
}

# ---- 1. the GPU --------------------------------------------------------------------------
Say "Step 1: GPU check"
$ErrorActionPreference = "Continue"
if (-not (Get-Command nvidia-smi -ErrorAction SilentlyContinue)) { Stop-Here "nvidia-smi not found: is the NVIDIA driver installed? Is this the laptop with the GPU?" }
$gpu = & nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version,power.limit --format=csv,noheader 2>$null
if ($LASTEXITCODE -ne 0 -or -not $gpu) { Stop-Here "nvidia-smi did not answer: is the NVIDIA driver installed?" }
Say "GPU: $gpu"
$free = [math]::Round((Get-PSDrive -Name (Get-Location).Drive.Name).Free / 1GB, 1)
Say "Free disk space on this drive: $free GB (about 20 GB are needed, 8 GB with -UseActivePython)"
if ($free -lt $MinFreeGB) { Stop-Here "less than $MinFreeGB GB free on this drive" }

# ---- 2. Python environment ---------------------------------------------------------------
if ($UseActivePython) {
    $py = (Get-Command python -ErrorAction SilentlyContinue).Source
    if (-not $py) { Stop-Here "python not found: run 'conda activate selfrag' first" }
    Say "Step 2: using the active Python: $py (conda environment: $env:CONDA_DEFAULT_ENV)"
    & $py -m pip freeze 2>$null | Set-Content "$logDir\env_before.txt"
    $missing = Get-PyText "import importlib.util as u; print(' '.join(m for m in ('torch','transformers','peft','accelerate','bitsandbytes','pyprover9') if not u.find_spec(m)))"
    if ($missing) {
        $names = $missing.Trim().Split(" ")
        if ($names -contains "torch" -or $names -contains "transformers") {
            Stop-Here "this environment has no torch or transformers: activate selfrag, or run without -UseActivePython"
        }
        $toInstall = $names | ForEach-Object { if ($_ -eq "pyprover9") { "pyprover9==0.0.32" } else { $_ } }
        Say "adding the missing packages: $($toInstall -join ', ')"
        Invoke-Py "$logDir\install_log.txt" (@("-m", "pip", "install") + $toInstall)
        & $py -m pip freeze 2>$null | Set-Content "$logDir\env_after.txt"
    } else {
        Say "all the packages are already there"
    }
    $recent = Get-PyText "import transformers; v = tuple(int(x) for x in transformers.__version__.split('.')[:2]); print(v >= (4, 56))"
    if ($recent -ne "True") { Stop-Here "transformers is too old for these scripts (needs 4.56 or newer): run without -UseActivePython" }
} else {
    Say "Step 2: Python environment finetune\.venv (the first time it downloads about 3 GB)"
    $py = "finetune\.venv\Scripts\python.exe"
    if (-not (Test-Path $py)) {
        & python -m venv finetune\.venv
        if (-not (Test-Path $py)) { Stop-Here "could not create the environment: is Python 3.10 to 3.13 installed and on the PATH?" }
    }
    $have = Get-PyText "import importlib.util as u; print(all(u.find_spec(m) for m in ('torch','transformers','peft','bitsandbytes','pyprover9')))"
    if ($have -ne "True") {
        Say "installing the packages (10 to 20 minutes)"
        Invoke-Py "$logDir\install_log.txt" @("-m", "pip", "install", "--upgrade", "pip")
        $ErrorActionPreference = "Continue"
        & $py -m pip install torch --index-url https://download.pytorch.org/whl/cu128 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath "$logDir\install_log.txt" -Append
        if ($LASTEXITCODE -ne 0) {
            Say "CUDA 12.8 build not available, trying CUDA 12.6"
            Invoke-Py "$logDir\install_log.txt" @("-m", "pip", "install", "torch", "--index-url", "https://download.pytorch.org/whl/cu126")
        }
        Invoke-Py "$logDir\install_log.txt" @("-m", "pip", "install", "transformers==5.23.0", "peft==0.22.0", "accelerate==1.16.0", "bitsandbytes", "pyprover9==0.0.32", "huggingface_hub")
    }
}
$cuda = Get-PyText "import torch; print(torch.cuda.is_available())"
if ($cuda -ne "True") { Stop-Here "PyTorch does not see the GPU (CPU-only build?). Send finetune\logs\install_log.txt." }
Say "PyTorch sees the GPU"

# ---- 3. the work --------------------------------------------------------------------------
$plan = @{
    "1.5b" = @{ hf = "Qwen/Qwen2.5-1.5B-Instruct"; key = "qwen2.5-1.5b"; minutes = $MaxMinutes15 }
    "3b"   = @{ hf = "Qwen/Qwen2.5-3B-Instruct";   key = "qwen2.5-3b";   minutes = $MaxMinutes3 }
}

if ($Smoke) {
    Say "SMOKE TEST: 10 training steps of the 1.5B model, then two answers from it. Send the logs afterwards."
    Invoke-Py "$logDir\smoke_log.txt" @("finetune\train.py", "--model", $plan["1.5b"].hf, "--out", "finetune\adapters\smoke",
        "--limit", "160", "--epochs", "1", "--accum", "16", "--dev-examples", "8")
    Invoke-Py "$logDir\smoke_log.txt" @("finetune\smoke_answer.py")
    Say "Smoke test finished. Send finetune\logs\smoke_log.txt and run_log.txt (or git add finetune/logs, commit, push)."
    exit 0
}

foreach ($name in $Models.Split(",")) {
    $name = $name.Trim()
    if (-not $plan.ContainsKey($name)) { Stop-Here "unknown model '$name' (use 1.5b or 3b)" }
    $p = $plan[$name]
    $adapter = "finetune\adapters\$($p.key)-ft"
    $trainLog = "$logDir\train_$($p.key).txt"
    $finished = (Test-Path "$adapter\train_log.json") -and (Select-String -Path "$adapter\train_log.json" -Pattern '"saved": "final' -Quiet)

    if ($finished) {
        Say "Step 3 ($name): training already finished, skipped"
    } else {
        Say "Step 3 ($name): training $($p.hf), at most $($p.minutes) minutes (the first time it downloads the model)"
        Invoke-Py $trainLog @("finetune\train.py", "--model", $p.hf, "--out", $adapter, "--epochs", "2", "--max-minutes", "$($p.minutes)")
    }
    if (Test-Path "$adapter\train_log.json") { Copy-Item "$adapter\train_log.json" "$logDir\train_log_$($p.key).json" -Force }

    $todo = @()
    foreach ($variant in @("base", "ft")) {
        if (-not (Test-Path "results\local-$($p.key)-$variant\results.json")) { $todo += "local:$($p.key)-$variant" }
    }
    if ($todo.Count -gt 0) {
        Say "Step 4 ($name): the 20 scenarios with $($todo -join ', ') (a few minutes each)"
        Invoke-Py "$logDir\eval_$($p.key).txt" (@("run.py", "--models") + $todo)
    } else {
        Say "Step 4 ($name): already evaluated, skipped"
    }

    $zip = "finetune_results_$($p.key).zip"
    $items = @("results", "cache", "finetune\adapters", "finetune\logs") | Where-Object { Test-Path $_ }
    Compress-Archive -Path $items -DestinationPath $zip -Force
    Say "Step 5 ($name): results packed in $zip"

    if ($Push) {
        Say "Step 6 ($name): git, the results go to the branch gpu-results (the adapters stay on this laptop)"
        $ErrorActionPreference = "Continue"
        & git checkout -- results/summary.md 2>$null          # run.py rewrote it with the local models only: not part of the push
        & git checkout -B gpu-results 2>&1 | ForEach-Object { "$_" }
        & git add results/local-* cache finetune/logs 2>&1 | ForEach-Object { "$_" }
        & git commit -m "GPU results, $($p.key): base and fine-tuned model on the 20 scenarios" 2>&1 | ForEach-Object { "$_" }
        & git push -u origin gpu-results 2>&1 | ForEach-Object { "$_" }
        if ($LASTEXITCODE -ne 0) { Say "the push did not work (write access? logged in to GitHub?). Nothing is lost: send $zip instead." }
        else { Say "pushed to origin/gpu-results" }
    }
}
Say "ALL DONE."
