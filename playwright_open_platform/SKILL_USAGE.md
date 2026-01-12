# xiaoxi-student-test 技能使用指南

## 技能概述

`xiaoxi-student-test` 是一个 Claude Code 技能，用于自动化运行小希留学平台的学生申请流程测试。

**技能文件:** `xiaoxi-student-test.skill`

## 安装方法

### 方法1: 导入技能文件

在 Claude Code 中导入 `xiaoxi-student-test.skill` 文件即可自动加载该技能。

### 方法2: 手动配置

将技能文件放在 Claude Code 的技能目录：
```
~/.claude/skills/xiaoxi-student-test.skill
```

## 快速开始

### 1. 运行完整测试

```bash
python scripts/run_test.py
```

这会执行完整的学生申请流程：
- 登录系统
- 添加学生
- 填写申请资料（第3步）
- 上传签证资料（第6步）

### 2. 指定签证国家

```bash
# 为英国上传签证资料
python scripts/run_test.py --country "英国"

# 支持的国家：
# - 澳大利亚
# - 英国
# - 新西兰/pathway
# - 新西兰/非pathway
# - 美国
# - 加拿大
```

### 3. 快速调试模式

```bash
# 跳过文件上传（加速表单填写调试）
python scripts/run_test.py --skip-upload

# 跳过第6步签证资料
python scripts/run_test.py --skip-step6

# 组合使用
python scripts/run_test.py --skip-upload --skip-step6
```

## 使用脚本详解

### scripts/run_test.py

完整的学生申请流程测试脚本。

**参数:**
- `--country <国家>` - 指定签证国家
- `--skip-upload` - 跳过文件上传
- `--skip-step6` - 跳过第6步签证资料
- `--quiet` - 减少输出信息

**示例:**
```bash
# 快速测试（跳过上传）
python scripts/run_test.py --skip-upload

# 完整测试英国流程
python scripts/run_test.py --country "英国"

# 仅测试表单（不测试签证）
python scripts/run_test.py --skip-step6
```

### scripts/run_visa_test.py

专门用于第6步签证资料上传的测试脚本。

**用法:**
```bash
python scripts/run_visa_test.py <国家> [选项]
```

**参数:**
- `<国家>` - 必填，签证国家
- `--student-id <ID>` - 可选，指定学生ID
- `--quiet` - 减少输出信息

**示例:**
```bash
# 为英国上传签证资料
python scripts/run_visa_test.py "英国"

# 为指定学生上传
python scripts/run_visa_test.py "澳大利亚" --student-id "XT1054712"
```

## 环境变量配置

### PowerShell

```powershell
$env:VISA_COUNTRY="新西兰/pathway"
pytest test_case/test_student.py::test_connect_browser -v -s
```

### Command Prompt

```cmd
set VISA_COUNTRY=英国
pytest test_case/test_student.py::test_connect_browser -v -s
```

### Linux/macOS

```bash
export VISA_COUNTRY="英国"
pytest test_case/test_student.py::test_connect_browser -v -s
```

## 支持的国家

| 国家名 | 代码 |
|--------|------|
| 澳大利亚 | `澳大利亚` |
| 英国 | `英国` |
| 新西兰(Pathway) | `新西兰/pathway` |
| 新西兰(非Pathway) | `新西兰/非pathway` |
| 美国 | `美国` |
| 加拿大 | `加拿大` |

## 测试流程详解

### 完整流程

```
1. 登录系统 (conftest.py)
   ↓
2. 关闭首页弹窗
   ↓
3. 添加学生 (选择学段和国家)
   ↓
4. 进入八步流程页面
   ↓
5. 第2步：确定申请院校 (定校信息)
   ↓
6. 第3步：提交申请资料
   ├─ 上传9个材料文件
   └─ 填写表单 (个人信息、教育经历、签证历史等)
   ↓
7. 保存表单 (不提交)
   ↓
8. 第6步：提交签证资料
   ├─ 导航到第6步页面
   ├─ 切换到指定国家Tab
   └─ 上传签证附件 (不点击确定)
   ↓
9. 完成
```

## 输出文件

测试完成后会在项目目录生成以下文件：

### 截图证据
- `debug.png` - 调试截图
- `tmp/qa/after_save.png` - 第3步保存后截图
- `tmp/qa/after_step6_upload.png` - 第6步上传后全页截图
- `tmp/qa/step2_failed.png` - 第2步失败截图（如果失败）
- `tmp/qa/step6_failed.png` - 第6步失败截图（如果失败）

### 其他文件
- `tmp/qa/step6_upload_plan.json` - 第6步上传计划
- `report/report.html` - 完整测试报告

## 常见使用场景

### 场景1: 完整测试流程

从头到尾运行完整的学生申请流程：

```bash
python scripts/run_test.py --country "英国"
```

### 场景2: 快速调试表单填写

跳过文件上传和签证步骤，快速测试表单填写逻辑：

```bash
python scripts/run_test.py --skip-upload --skip-step6
```

### 场景3: 测试特定国家签证

为多个国家运行签证资料上传测试：

```bash
# 英国
python scripts/run_visa_test.py "英国"

# 澳大利亚
python scripts/run_visa_test.py "澳大利亚"

# 新西兰/pathway
python scripts/run_visa_test.py "新西兰/pathway"
```

### 场景4: 批量测试

为多个国家依次运行完整测试：

```bash
for country in "英国" "澳大利亚" "美国"; do
    echo "测试国家: $country"
    python scripts/run_test.py --country "$country"
done
```

## 故障排查

### 问题1: 环境配置问题

如果遇到模块找不到的错误：

```bash
pip install playwright pytest pytest-html pyyaml
playwright install
```

### 问题2: 表单填写失败

检查日志输出和截图：

```bash
# 跳过上传，快速定位问题
python scripts/run_test.py --skip-upload

# 查看 debug.png 和 tmp/qa 目录下的截图
```

### 问题3: 签证资料上传失败

检查：
1. 国家名称是否正确（区分斜杠和中文）
2. 测试文件是否存在：`E:\Desktop\小希\测试数据\q13.pdf`
3. 查看 `tmp/qa/step6_failed.png` 了解失败原因

### 问题4: 首页弹窗无法关闭

如果弹窗选择器已更改，需要更新代码：
- 查看 `debug.png` 截图
- 修改 `test_case/test_student.py` 中的选择器

## 技能内容结构

```
xiaoxi-student-test/
├── SKILL.md                          # 技能主文件
├── scripts/
│   ├── run_test.py                   # 主测试脚本
│   └── run_visa_test.py              # 签证资料上传脚本
└── references/
    ├── countries.md                  # 国家列表说明
    └── troubleshooting.md            # 故障排查指南
```

## 与现有代码的集成

该技能是对现有 `test_case/test_student.py` 的封装，提供了：

1. **便捷的命令行接口** - 通过 `run_test.py` 脚本简化使用
2. **灵活的参数配置** - 通过命令行参数控制测试行为
3. **完整的文档** - 参考文件提供详细的使用说明和故障排查

现有的测试代码保持不变，技能只是提供了更好的使用方式。

## 技能优势

✅ **简化使用** - 不需要记复杂的 pytest 命令
✅ **灵活配置** - 通过参数快速调整测试行为
✅ **完整文档** - 包含参考文档和故障排查指南
✅ **可复用脚本** - 可以在其他项目中复用

## 后续优化建议

如果要进一步优化该技能：

1. **多浏览器支持** - 添加 `--browser` 参数
2. **批量测试** - 添加配置文件支持批量运行
3. **性能测试** - 添加性能指标收集
4. **报告增强** - 集成更详细的测试报告
5. **异步并发** - 支持同时打开多个浏览器实例

## 获取帮助

如需更多帮助：

1. 查看 `references/countries.md` - 国家列表和配置
2. 查看 `references/troubleshooting.md` - 常见问题排查
3. 查看 `SKILL.md` - 完整技能文档
4. 查看项目中的 `运行指南.md` - 详细的运行说明

---

**创建日期:** 2025-01-07
**技能版本:** 1.0
**支持平台:** Windows, macOS, Linux
