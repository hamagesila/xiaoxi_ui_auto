# PowerShell 测试运行脚本
# 用法: .\run_test.ps1 -Env testing -Country 英国 -Headless false

param(
    [string]$Env = "testing",
    [string]$Country = "",
    [string]$Headless = "",
    [switch]$SkipUpload,
    [switch]$SkipStep6,
    [string]$PdfDir = ""
)

Write-Host "=== 小希留学平台自动化测试 ===" -ForegroundColor Green
Write-Host ""

# 设置环境
$env:ENV = $Env
Write-Host "✓ 环境: $Env" -ForegroundColor Cyan

# 设置国家（如果指定）
if ($Country) {
    $env:VISA_COUNTRY = $Country
    Write-Host "✓ 国家: $Country" -ForegroundColor Cyan
}

# 设置无头模式（如果指定）
if ($Headless) {
    $env:HEADLESS = $Headless
    Write-Host "✓ 无头模式: $Headless" -ForegroundColor Cyan
}

# 设置跳过上传
if ($SkipUpload) {
    $env:SKIP_UPLOAD = '1'
    Write-Host "✓ 跳过文件上传" -ForegroundColor Yellow
}

# 设置跳过步骤6
if ($SkipStep6) {
    $env:SKIP_STEP6 = '1'
    Write-Host "✓ 跳过签证资料" -ForegroundColor Yellow
}

# 设置PDF目录
if ($PdfDir) {
    $env:PDF_DIR = $PdfDir
    Write-Host "✓ PDF目录: $PdfDir" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "开始运行测试..." -ForegroundColor Green
Write-Host "================================" -ForegroundColor Gray
Write-Host ""

# 运行测试
pytest test_case/test_student.py::test_connect_browser -v -s

Write-Host ""
Write-Host "================================" -ForegroundColor Gray
Write-Host "测试完成！" -ForegroundColor Green
