param([string]$DocumentPath,[string]$PdfPath)
$ErrorActionPreference = 'Stop'
$reportWord = $null
$reportDocument = $null
try {
    $reportWord = New-Object -ComObject Word.Application
    $reportWord.Visible = $false
    $reportWord.DisplayAlerts = 0
    $reportWord.AutomationSecurity = 3
    $reportDocument = $reportWord.Documents.Open($DocumentPath, $false, $false)
    $reportDocument.Repaginate()
    $null = $reportDocument.Fields.Update()
    foreach ($reportContents in $reportDocument.TablesOfContents) { $reportContents.Update() }
    foreach ($reportFigures in $reportDocument.TablesOfFigures) { $reportFigures.Update() }
    $reportDocument.Repaginate()
    foreach ($reportContents in $reportDocument.TablesOfContents) { $reportContents.UpdatePageNumbers() }
    foreach ($reportFigures in $reportDocument.TablesOfFigures) { $reportFigures.UpdatePageNumbers() }
    $reportDocument.Save()
    $reportDocument.ExportAsFixedFormat($PdfPath,17)
    Write-Output ('Pages: ' + $reportDocument.ComputeStatistics(2))
    Write-Output ('TOC: ' + $reportDocument.TablesOfContents.Count + ' figure/table lists: ' + $reportDocument.TablesOfFigures.Count)
} finally {
    if ($null -ne $reportDocument) { $reportDocument.Close(0) }
    if ($null -ne $reportWord) { $reportWord.Quit() }
}
