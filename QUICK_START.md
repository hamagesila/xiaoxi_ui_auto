# PowerShell 快速开始指南

## ⚡ 最常用命令

### 1. TEST环境（默认）
```powershell
pytest test_case/test_student.py::test_connect_browser -v -s
```

### 2. UAT环境
```powershell
$env:ENV='uat'; pytest test_case/test_student.py::test_connect_browser -v -s
```

### 3. 指定国家
```powershell
$env:ENV='uat'; $env:VISA_COUNTRY='英国'; pytest test_case/test_student.py::test_connect_browser -v -s
```

### 4. 快速运行（跳过上传）
```powershell
$env:SKIP_UPLOAD='1'; $env:SKIP_STEP6='1'; pytest test_case/test_student.py::test_connect_browser -v -s
```

---

## 🔧 PowerShell 语法详解

### 语法1：单行设置（推荐）
```powershell
$env:ENV='uat'; $env:VISA_COUNTRY='英国'; pytest test_case/test_student.py::test_connect_browser -v -s
```
✅ 简洁高效，仅对当前命令有效

### 语法2：分步设置
```powershell
$env:ENV='uat'
$env:VISA_COUNTRY='英国'
$env:HEADLESS='true'
pytest test_case/test_student.py::test_connect_browser -v -s
```
✅ 清晰易读，对后续所有命令有效

### 语法3：使用脚本（最方便）
```powershell
.\run_test.ps1 -Env uat -Country 英国 -Headless true
```
✅ 最方便，自动处理所有配置

---

## 📋 完整参数表

| 参数 | 说明 | 示例 |
|------|------|------|
| `ENV` | 环境选择 | `$env:ENV='uat'` |
| `VISA_COUNTRY` | 签证国家 | `$env:VISA_COUNTRY='英国'` |
| `HEADLESS` | 无头模式 | `$env:HEADLESS='true'` |
| `SKIP_UPLOAD` | 跳过上传 | `$env:SKIP_UPLOAD='1'` |
| `SKIP_STEP6` | 跳过步骤6 | `$env:SKIP_STEP6='1'` |
| `PDF_DIR` | PDF目录 | `$env:PDF_DIR='./my_pdfs'` |

---

## 🌍 支持的国家

```powershell
$env:VISA_COUNTRY='英国'          # UK
$env:VISA_COUNTRY='澳大利亚'      # AU
$env:VISA_COUNTRY='新西兰'        # NZ
$env:VISA_COUNTRY='美国'          # US
$env:VISA_COUNTRY='加拿大'        # CA
```

---

## 💻 复制粘贴命令

### TEST环境 - 快速运行
```powershell
$env:SKIP_UPLOAD='1'; $env:SKIP_STEP6='1'; pytest test_case/test_student.py::test_connect_browser -v -s
```

### TEST环境 - 完整运行
```powershell
pytest test_case/test_student.py::test_connect_browser -v -s
```

### UAT环境 - 快速运行
```powershell
$env:ENV='uat'; $env:SKIP_UPLOAD='1'; $env:SKIP_STEP6='1'; pytest test_case/test_student.py::test_connect_browser -v -s
```

### UAT环境 - 完整运行
```powershell
$env:ENV='uat'; pytest test_case/test_student.py::test_connect_browser -v -s
```

### UAT环境 - 指定英国
```powershell
$env:ENV='uat'; $env:VISA_COUNTRY='英国'; pytest test_case/test_student.py::test_connect_browser -v -s
```

### UAT环境 - 指定澳大利亚 + 无头模式
```powershell
$env:ENV='uat'; $env:VISA_COUNTRY='澳大利亚'; $env:HEADLESS='true'; pytest test_case/test_student.py::test_connect_browser -v -s
```

---

## 🎯 使用脚本的方式

### 方式1：基础用法
```powershell
.\run_test.ps1
```
✅ 使用所有默认值（TEST环境）

### 方式2：指定环境
```powershell
.\run_test.ps1 -Env uat
```
✅ 运行UAT环境

### 方式3：指定环境和国家
```powershell
.\run_test.ps1 -Env uat -Country 英国
```
✅ UAT环境 + 英国

### 方式4：所有参数
```powershell
.\run_test.ps1 -Env uat -Country 英国 -Headless true -SkipStep6
```
✅ 完整配置

### 方式5：快速运行
```powershell
.\run_test.ps1 -SkipUpload -SkipStep6
```
✅ 跳过上传和签证资料

---

## ⚠️ 常见错误和解决方案

### 错误：`无法将"ENV=uat"项识别为`
**原因**: 使用了 Bash/CMD 语法，而不是 PowerShell 语法
**解决**: 使用 `$env:ENV='uat'` 代替 `ENV=uat`

### 错误：`无法加载文件 run_test.ps1`
**原因**: PowerShell 执行策略限制
**解决**:
```powershell
# 临时允许执行当前脚本
powershell -ExecutionPolicy Bypass -File .\run_test.ps1

# 或者在 PowerShell 中执行
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\run_test.ps1
```

### 错误：环境变量未生效
**原因**: 脚本设置的环境变量只对当前 PowerShell 会话有效
**解决**:
```powershell
# 在运行 pytest 之前设置环境变量
$env:ENV='uat'
pytest test_case/test_student.py::test_connect_browser -v -s
```

---

## 📝 批处理脚本（CMD）用法

如果更喜欢使用 CMD，可以使用批处理脚本：

```cmd
REM 基础运行
run_test.bat

REM 指定环境
run_test.bat uat

REM 指定环境和国家
run_test.bat uat 英国
```

---

## 🔍 验证环境变量

### 检查当前环境变量
```powershell
# 查看所有环境变量
Get-ChildItem env: | grep ENV

# 或者
$env:ENV
$env:VISA_COUNTRY
```

### 运行前确认配置
```powershell
# 查看将要使用的配置
Write-Host "ENV=$($env:ENV)"
Write-Host "VISA_COUNTRY=$($env:VISA_COUNTRY)"
Write-Host "HEADLESS=$($env:HEADLESS)"
```

---

## 📊 性能建议

| 场景 | 推荐命令 | 时间 |
|------|---------|------|
| 快速验证 | `$env:SKIP_UPLOAD='1'; $env:SKIP_STEP6='1'; pytest ...` | ~2.5分钟 |
| 完整测试 | `pytest test_case/test_student.py::test_connect_browser -v -s` | ~3分钟 |
| UAT验证 | `$env:ENV='uat'; pytest ...` | ~3分钟 |
| CI/CD自动化 | `$env:HEADLESS='true'; pytest ...` | ~3分钟 |

---

## 💡 贴士

1. **复制粘贴快速命令**: 直接从上面的 "复制粘贴命令" 部分复制
2. **使用脚本更方便**: `.\run_test.ps1 -Env uat -Country 英国`
3. **保持 PowerShell 开放**: 环境变量只在当前窗口有效
4. **使用 `-SkipUpload` 快速调试**: 跳过耗时的文件上传

---

**最后更新**: 2026-01-18
**PowerShell 版本**: 7.0+
