param([string]$Source,[string]$Destination,[switch]$UpdateFields)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
  $doc = $word.Documents.Open($Source, $false, -not $UpdateFields, $false)
  if ($UpdateFields) {
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($tof in $doc.TablesOfFigures) { $tof.Update() }
    $doc.Fields.Update() | Out-Null
  }
  $doc.ExportAsFixedFormat($Destination, 17)
  if ($UpdateFields) { $doc.Save() }
  Write-Output $Destination
}
finally {
  if ($null -ne $doc) { $doc.Close($false) }
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
