param(
    [Parameter(Mandatory = $true)]
    [string]$ManifestPath,

    [Parameter(Mandatory = $true)]
    [string]$OutputDirectory
)

$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName System.Speech

$resolvedManifest = (Resolve-Path -LiteralPath $ManifestPath).Path
$resolvedOutput = [System.IO.Path]::GetFullPath($OutputDirectory)
[System.IO.Directory]::CreateDirectory($resolvedOutput) | Out-Null

$items = Get-Content -Raw -LiteralPath $resolvedManifest | ConvertFrom-Json
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speaker.Rate = -1
$speaker.Volume = 100

$englishVoice = $speaker.GetInstalledVoices() |
    Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -like 'en-*' } |
    Select-Object -First 1

if ($null -ne $englishVoice) {
    $speaker.SelectVoice($englishVoice.VoiceInfo.Name)
}

try {
    foreach ($item in $items) {
        $filename = ('{0:D2}.wav' -f [int]$item.index)
        $target = Join-Path $resolvedOutput $filename
        $speaker.SetOutputToWaveFile($target)
        [void]$speaker.Speak([string]$item.narration)
        $speaker.SetOutputToNull()
    }
}
finally {
    $speaker.Dispose()
}

