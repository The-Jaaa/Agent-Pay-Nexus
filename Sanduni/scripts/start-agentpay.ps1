param([switch]$EnvOnly)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$envPath = Join-Path (Get-Location) '.env'
$secretNames = @(
    'POSTGRES_PASSWORD', 'ADMIN_TOKEN', 'MERCHANT_SIGNING_SECRET',
    'TRUSTED_SURFACE_SIGNING_SECRET', 'SHOPPING_SERVICE_TOKEN',
    'MERCHANT_SERVICE_TOKEN', 'WALLET_SERVICE_TOKEN',
    'BANK_SERVICE_TOKEN', 'AUDIT_SERVICE_TOKEN'
)

function Invoke-Docker {
    param([string[]]$Arguments)
    # Capture native output, including errors, before deciding what is safe to display.
    $ErrorActionPreference = 'Continue'
    $lines = @(& docker @Arguments 2>&1 | ForEach-Object { $_.ToString() })
    [pscustomobject]@{ ExitCode = $LASTEXITCODE; Lines = $lines }
}

function Test-DockerReady {
    param([int]$TimeoutMilliseconds = 5000)
    # A stuck CLI probe must not extend the Docker Desktop readiness deadline.
    $process = [Diagnostics.Process]::new()
    try {
        $process.StartInfo.FileName = (Get-Command docker -CommandType Application | Select-Object -First 1).Source
        $process.StartInfo.Arguments = 'info'
        $process.StartInfo.UseShellExecute = $false
        $process.StartInfo.CreateNoWindow = $true
        $process.StartInfo.RedirectStandardOutput = $true
        $process.StartInfo.RedirectStandardError = $true
        if (-not $process.Start()) { return $false }
        $process.BeginOutputReadLine()
        $process.BeginErrorReadLine()
        if (-not $process.WaitForExit($TimeoutMilliseconds)) {
            $process.Kill()
            return $false
        }
        return $process.ExitCode -eq 0
    } catch {
        return $false
    } finally {
        $process.Dispose()
    }
}

function New-SettingsFile {
    $template = [IO.File]::ReadAllLines((Join-Path (Get-Location) '.env.example'))
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $lines = foreach ($line in $template) {
            $name = ($line -split '=', 2)[0]
            if ($secretNames -contains $name) {
                $bytes = New-Object byte[] 32
                $rng.GetBytes($bytes)
                $value = [Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+', '-').Replace('/', '_')
                "$name=$value"
            } else {
                $line
            }
        }
    } finally {
        $rng.Dispose()
    }

    # CreateNew also protects an existing file if another start runs concurrently.
    $stream = [IO.File]::Open($envPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
    try {
        $writer = [IO.StreamWriter]::new($stream, [Text.UTF8Encoding]::new($false))
        try {
            $writer.NewLine = [string][char]10
            foreach ($line in $lines) { $writer.WriteLine($line) }
        } finally {
            $writer.Dispose()
        }
    } finally {
        $stream.Dispose()
    }
}

function Read-SettingsFile {
    $settings = @{}
    foreach ($line in [IO.File]::ReadAllLines($envPath)) {
        if ($line -match '^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$') {
            $name = $Matches[1]
            $value = $Matches[2].Trim()
            if ($value -match '^"([^"]*)"') {
                $value = $Matches[1]
            } elseif ($value -match "^'([^']*)'") {
                $value = $Matches[1]
            } else {
                $value = ($value -replace '(^|\s+)#.*$', '').Trim()
            }
            $settings[$name] = $value
        }
    }
    return $settings
}

function Get-RequestedPort {
    param([string]$Name, [int]$Default)
    if ([string]::IsNullOrWhiteSpace($settings[$Name])) { return $Default }

    $port = 0
    if (-not [int]::TryParse($settings[$Name], [ref]$port) -or $port -lt 1 -or $port -gt 65535) {
        Write-Host "Invalid $Name in Sanduni\.env. Set it to a port number from 1 to 65535 and try again."
        exit 1
    }
    return $port
}

function Get-PublishedPort {
    param([string]$Service, [int]$ContainerPort)
    if (-not (Test-Path -LiteralPath 'docker-compose.yml') -or
        -not (Get-Command docker -CommandType Application -ErrorAction SilentlyContinue)) {
        return
    }
    $running = Invoke-Docker -Arguments @('compose', 'ps', '--status', 'running', '--quiet', $Service)
    if ($running.ExitCode -ne 0 -or $running.Lines.Count -eq 0) { return }
    $published = Invoke-Docker -Arguments @('compose', 'port', $Service, [string]$ContainerPort)
    if ($published.ExitCode -eq 0) {
        foreach ($line in $published.Lines) {
            if ($line -match ':(\d+)\s*$') { [int]$Matches[1] }
        }
    }
}

function Test-FreePort {
    param([int]$Port)
    $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Any, $Port)
    try {
        $listener.ExclusiveAddressUse = $true
        $listener.Start()
        return $true
    } catch [Net.Sockets.SocketException] {
        return $false
    } finally {
        $listener.Stop()
    }
}

function Select-Port {
    param([int]$Requested, [int[]]$RunningPorts, [int[]]$Fallbacks, [int]$Reserved = 0)
    if ($Requested -ne $Reserved -and ($RunningPorts -contains $Requested -or (Test-FreePort -Port $Requested))) {
        return $Requested
    }
    foreach ($candidate in $Fallbacks) {
        if ($candidate -ne $Reserved -and (Test-FreePort -Port $candidate)) {
            if ($Requested -eq $Reserved) {
                Write-Host "Port $Requested is reserved for the web container, so AgentPay will use API port $candidate."
            } else {
                Write-Host "Port $Requested is used by another program, so AgentPay will use port $candidate."
            }
            return $candidate
        }
    }
    Write-Host "Port $Requested and all alternatives ($($Fallbacks[0])-$($Fallbacks[-1])) are in use. Free one of these ports and try again."
    exit 1
}

function Format-PortSetting {
    param([string]$Text, [string]$Name, [int]$Port)
    $pattern = "(?m)^[ \t]*(?:export[ \t]+)?$Name[ \t]*=[^\r\n]*"
    if ([regex]::IsMatch($Text, $pattern)) {
        return [regex]::Replace($Text, $pattern, "$Name=$Port")
    }
    $newline = [string][char]10
    if ($Text.Contains(([string][char]13 + [char]10))) { $newline = [string][char]13 + [char]10 }
    if ($Text.Length -gt 0 -and -not $Text.EndsWith([string][char]10)) { $Text += $newline }
    return $Text + "$Name=$Port" + $newline
}

function Show-StartFailure {
    $logs = Invoke-Docker -Arguments @('compose', 'logs', 'api', '--tail', '80')
    if (($logs.Lines -join [char]10) -match 'password authentication failed') {
        Write-Host 'This PC has an older AgentPay database with a different password. Double-click reset-agentpay.bat to delete the old demo data and start fresh.'
        return
    }

    # Omit lines containing credential assignments, known private values or token-like data.
    $privateName = '^(?:.*(?:PASSWORD|TOKEN|SECRET|API_KEY|KEY_ID)$|DATABASE_URL|(?:GEMINI|AMP|AGENTID|WSO2)_.*)$'
    $privateValues = @(
        foreach ($name in $settings.Keys) {
            if ($name -match $privateName -and $settings[$name]) { $settings[$name] }
        }
        foreach ($entry in [Environment]::GetEnvironmentVariables().GetEnumerator()) {
            if ($entry.Key -match $privateName -and $entry.Value) { [string]$entry.Value }
        }
    )
    $safeLines = foreach ($line in ($logs.Lines | Select-Object -Last 25)) {
        if ($line -match '(?i)password|token|secret|authorization|api[_ -]?key|credential|eyJ[\w-]+\.[\w-]+\.[\w-]+|AIza[\w-]{20,}|sk-[A-Za-z0-9]{20,}|gh[pousr]_[\w]{20,}|://[^/\s]+@') { continue }
        $private = $false
        foreach ($value in $privateValues) {
            if ($line.Contains($value)) { $private = $true; break }
        }
        if (-not $private) { $line }
    }
    Write-Host 'AgentPay could not start. Recent API log lines (private values omitted):'
    $safeLines | ForEach-Object { Write-Host $_ }

    $status = Invoke-Docker -Arguments @('compose', 'ps', '--all', '--format', 'json')
    try {
        $containers = ($status.Lines | Where-Object { $_ -match '^\s*[\[{]' }) -join [char]10
        if ($containers.TrimStart().StartsWith('[')) {
            $rows = ConvertFrom-Json -InputObject $containers
        } else {
            $rows = foreach ($line in ($containers -split '\r?\n')) {
                if ($line) { ConvertFrom-Json -InputObject $line }
            }
        }
        foreach ($row in $rows) {
            if ($row.Service -in @('db', 'api', 'web') -and $row.State -in @('created', 'running', 'restarting', 'exited', 'dead', 'paused', 'removing')) {
                $health = if ($row.Health -in @('starting', 'healthy', 'unhealthy')) { " ($($row.Health))" } else { '' }
                Write-Host "$($row.Service): $($row.State)$health"
            }
        }
        if (-not $rows) { Write-Host 'No AgentPay containers were found.' }
    } catch {
        Write-Host 'Container status is unavailable.'
    }
    Write-Host 'Check Docker Desktop and the container status above, then double-click start-agentpay.bat again.'
}

try {
    if (-not $EnvOnly) {
        Write-Host '[1/5] Checking Docker...'
        if (-not (Get-Command docker -CommandType Application -ErrorAction SilentlyContinue)) {
            Write-Host 'Install Docker Desktop from https://www.docker.com/products/docker-desktop/ then double-click start-agentpay.bat again.'
            exit 1
        }

        Write-Host '[2/5] Checking Docker engine...'
        if (-not (Test-DockerReady)) {
            $desktop = Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe'
            if (Test-Path -LiteralPath $desktop) {
                Start-Process -FilePath $desktop -WindowStyle Hidden
            }
            $deadline = [DateTime]::UtcNow.AddSeconds(180)
            $ready = $false
            while (-not $ready -and [DateTime]::UtcNow -lt $deadline) {
                Write-Host '.' -NoNewline
                $remaining = [int][Math]::Max(0, ($deadline - [DateTime]::UtcNow).TotalMilliseconds)
                Start-Sleep -Milliseconds ([Math]::Min(5000, $remaining))
                $remaining = [int][Math]::Max(0, ($deadline - [DateTime]::UtcNow).TotalMilliseconds)
                if ($remaining -gt 0) {
                    $ready = Test-DockerReady -TimeoutMilliseconds ([Math]::Min(5000, $remaining))
                }
            }
            Write-Host ''
            if (-not $ready) {
                Write-Host "Open Docker Desktop and wait for 'Engine running', then try again."
                exit 1
            }
        }
    }

    Write-Host '[3/5] Checking settings...'
    if (-not (Test-Path -LiteralPath $envPath)) {
        New-SettingsFile
        Write-Host 'Created .env with new private values.'
    } else {
        Write-Host 'Using existing .env.'
    }
    $settings = Read-SettingsFile
    foreach ($name in $secretNames[0..3]) {
        if ([string]::IsNullOrWhiteSpace($settings[$name])) {
            Write-Host "Missing $name in Sanduni\.env. Set this private value in Notepad and try again."
            exit 1
        }
    }

    Write-Host '[4/5] Checking ports...'
    $requestedWeb = Get-RequestedPort -Name 'WEB_PORT' -Default 8080
    $requestedApi = Get-RequestedPort -Name 'API_PORT' -Default 8000
    $webPort = Select-Port -Requested $requestedWeb -RunningPorts @(Get-PublishedPort -Service 'web' -ContainerPort 80) -Fallbacks (8090..8099)
    $apiPort = Select-Port -Requested $requestedApi -RunningPorts @(Get-PublishedPort -Service 'api' -ContainerPort 8000) -Fallbacks (8001..8009) -Reserved $webPort
    if ($webPort -ne $requestedWeb -or $apiPort -ne $requestedApi) {
        $text = [IO.File]::ReadAllText($envPath)
        $original = [IO.File]::ReadAllBytes($envPath)
        $bom = $original.Length -ge 3 -and $original[0] -eq 239 -and $original[1] -eq 187 -and $original[2] -eq 191
        if ($webPort -ne $requestedWeb) { $text = Format-PortSetting -Text $text -Name 'WEB_PORT' -Port $webPort }
        if ($apiPort -ne $requestedApi) { $text = Format-PortSetting -Text $text -Name 'API_PORT' -Port $apiPort }
        [IO.File]::WriteAllText($envPath, $text, [Text.UTF8Encoding]::new($bom))
    }
    if ($EnvOnly) { exit 0 }

    # Compose gives process variables precedence over .env; use the checked ports.
    $env:WEB_PORT = [string]$webPort
    $env:API_PORT = [string]$apiPort
    Write-Host '[5/5] Starting AgentPay (this may take a few minutes)...'
    $result = Invoke-Docker -Arguments @('compose', 'up', '-d', '--build', '--wait')
    if ($result.ExitCode -ne 0) {
        Show-StartFailure
        exit 1
    }

    $url = "http://localhost:$webPort"
    Write-Host "AgentPay is running: $url"
    Write-Host 'Audit Console token: open Sanduni\.env in Notepad and copy the value after ADMIN_TOKEN=.'
    try {
        Start-Process $url
    } catch {
        Write-Host 'Open the address above in your browser.'
    }
    exit 0
} catch {
    Write-Host 'AgentPay setup failed. Check Docker Desktop and that Sanduni\.env and .env.example can be accessed, then try again.'
    exit 1
}
