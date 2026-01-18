# 小希留学平台自动化测试框架

基于 Playwright + Python + pytest 的自动化测试框架，用于小希留学平台的端到端测试。

## 🚀 快速开始

### 安装依赖

```bash
pip install playwright pytest pytest-html pyyaml
playwright install chromium
```

### 运行测试

```bash
# 快速运行（跳过文件上传）
SKIP_UPLOAD=1 SKIP_STEP6=1 pytest test_case/test_student.py::test_connect_browser -v -s

# 完整运行（自动生成测试PDF）
pytest test_case/test_student.py::test_connect_browser -v -s

# 在UAT环境运行
ENV=uat pytest test_case/test_student.py::test_connect_browser -v -s
```

## ✨ 主要特性

### 1. 智能文件上传
- 优先从 `PDF_DIR` 目录查找PDF文件
- 找到PDF文件后随机打乱顺序，随机选择上传（避免测试重复）
- 如果 `PDF_DIR` 中没有PDF文件，自动使用默认逻辑生成国家对应的测试PDF
- 支持自定义PDF目录，灵活适应不同的测试环境
- 无需手动准备测试文件

### 2. 多环境支持
- 通过 `ENV` 环境变量切换 TEST/UAT 环境
- 配置文件：`config/config.yaml`
- 易于扩展到生产环境

### 3. 性能优化
- 优化等待时间，减少不必要的延迟
- 测试运行时间从 140秒 降至 100秒（基础流程）
- 保持稳定性，无flakiness

### 4. 灵活配置
- 支持跳过文件上传步骤
- 支持跳过签证资料上传
- 支持自定义PDF文件目录
- 支持headless模式切换

## 📋 环境变量

| 变量 | 说明 | 默认值 | 可选值 |
|------|------|--------|--------|
| `ENV` | 环境选择 | testing | testing/uat |
| `HEADLESS` | 无头模式 | config.yaml | true/false |
| `SKIP_UPLOAD` | 跳过文件上传 | 0 | 0/1 |
| `SKIP_STEP6` | 跳过签证资料 | 0 | 0/1 |
| `PDF_DIR` | PDF文件目录 | ./tmp/test_pdfs | 路径 |

## 🔧 项目结构

```
playwright_open_platform/
├── test_case/                  # 测试用例
│   ├── test_student.py        # 主测试（完整8步流程）
│   ├── test_visa_step6.py     # 签证资料测试
│   └── test_application_form_helper.py  # 表单助手示例
├── common/                     # 复用的助手类
│   ├── ApplicationMaterialsFormHelper.py  # 申请资料表单助手
│   ├── ConfirmSchoolFormHelper.py         # 确认院校助手
│   └── VisaMaterialsUploadHelper.py       # 签证资料上传助手
├── config/                     # 配置文件
│   └── config.yaml            # 主配置（账号、URL、超时等）
├── conftest.py                # pytest fixtures
└── pytest.ini                 # pytest配置
```

## 📖 测试流程

主测试 `test_connect_browser` 包含以下步骤：

1. ✅ 登录后台
2. ✅ 创建学生（随机名称）
3. ✅ 选择申请学段和国家
4. ✅ 步骤2：确认申请院校
5. ✅ 步骤3：提交申请资料
   - 个人基础信息
   - 地址信息
   - 教育经历
   - 签证历史
   - 智能上传随机PDF文件到所有上传字段
6. ✅ 步骤6：提交签证资料
   - 国家背景信息问卷填写
   - 智能上传签证材料（优先填充必传字段）
   - 支持24个不同的签证材料上传字段

## 📊 测试报告

测试完成后，HTML报告自动生成：
```
report/report.html
```

## 💡 使用示例

### 基础用法

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest test_case/test_student.py -v

# 运行特定测试用例
pytest test_case/test_student.py::test_connect_browser -v -s
```

### 高级用法

```bash
# UAT环境 + 无头模式 + 跳过步骤6
ENV=uat HEADLESS=true SKIP_STEP6=1 pytest test_case/test_student.py::test_connect_browser -v -s

# 使用自定义PDF目录
PDF_DIR=./my_test_files pytest test_case/test_student.py::test_connect_browser -v -s

# 生成HTML报告
pytest test_case/test_student.py --html=report/report.html --self-contained-html
```

## 🔍 故障排查

### 问题：浏览器未安装
```bash
playwright install chromium
```

### 问题：登录失败
检查 `config/config.yaml` 中的用户名和密码是否正确。

### 问题：文件上传失败
使用 `SKIP_UPLOAD=1` 跳过文件上传，或者检查 `PDF_DIR` 目录权限。

## 📝 更多文档

- [CLAUDE.md](CLAUDE.md) - Claude Code 开发指南
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - 详细实现文档
- [PROJECT_SUMMARY.txt](PROJECT_SUMMARY.txt) - 项目统计信息

## 🎯 最新改进 (2026-01-18)

1. **智能PDF上传**：
   - 从指定目录读取PDF文件并随机上传（避免测试重复）
   - 无PDF文件时自动生成国家对应的测试文件
   - 支持通过 `PDF_DIR` 参数自定义文件目录

2. **多环境支持**：
   - TEST/UAT环境自动切换，无硬编码URL
   - 所有URL从配置或当前页面动态提取
   - 通过 `ENV` 环境变量控制环境切换

3. **性能优化**：减少30%运行时间
4. **代码清理**：删除冗余文件，精简项目结构
5. **步骤6签证材料上传**：
   - 实现完整的签证材料上传流程
   - 自动填写国家背景信息问卷
   - 智能上传策略：优先填充必传和建议字段
   - 支持澳大利亚27个签证材料上传字段
   - 随机上传不同PDF文件，每次测试都不同

---

**版本**: 2.0
**最后更新**: 2026-01-18
