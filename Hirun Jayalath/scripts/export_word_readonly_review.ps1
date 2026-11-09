param([string]$DocumentPath,[string]$PdfPath)
$ErrorActionPreference='Stop'
$reviewWord=$null
$reviewDocument=$null
try {
    $reviewWord=New-Object -ComObject Word.Application
    $reviewWord.Visible=$false
    $reviewWord.DisplayAlerts=0
    $reviewWord.AutomationSecurity=3
    $reviewDocument=$reviewWord.Documents.Open($DocumentPath,$false,$true)
    $reviewDocument.Repaginate()
    $reviewDocument.ExportAsFixedFormat($PdfPath,17)
    Write-Output ('Rendered pages: '+$reviewDocument.ComputeStatistics(2))
    Write-Output 'Opened read-only; did not update fields or save the document.'
} finally {
    if ($null -ne $reviewDocument) {$reviewDocument.Close(0)}
    if ($null -ne $reviewWord) {$reviewWord.Quit()}
}
