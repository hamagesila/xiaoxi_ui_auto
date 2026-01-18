# ApplicationMaterialsFormHelper - Python 表单助手类

## 概述

`ApplicationMaterialsFormHelper` 是一个为小希留学平台"提交申请资料"表单设计的Python助手类。它使用Playwright进行浏览器自动化，提供了简洁而强大的API来完成复杂的表单填写操作。

## 功能特性

✨ **核心功能**：
- 🎯 一键填写完整表单（`fill_complete_form()`）
- 📝 分段填写支持（个人信息、教育经历、签证历史等）
- ✅ 内置表单验证和错误检测
- 📋 详细的操作日志
- 🔍 灵活的错误处理
- 📊 完整的类型提示

## 文件位置

```
common/ApplicationMaterialsFormHelper.py
```

## 安装和导入

```python
from common.ApplicationMaterialsFormHelper import ApplicationMaterialsFormHelper
```

## 快速开始

### 基础使用

```python
# 初始化助手类
form_helper = ApplicationMaterialsFormHelper(page)

# 准备表单数据
form_data = {
    'personalInfo': {
        'firstName': 'Wei',
        'lastName': 'Zhang',
        'birthday': '1995-05-15',
        'gender': '男',
        'email': 'zhangwei@example.com',
        'phoneNumber': '13800138000',
    },
    'educationHistory': [
        {
            'degree': '本科',
            'country': 'China',
            'schoolName': 'Beijing University',
            'majorName': 'Computer Science',
            'startDate': '2017-09',
            'endDate': '2021-06',
        },
    ],
    'visaHistory': {
        'hasCurrentVisa': False,
        'hasRejection': False,
        'hasDeportation': False,
    },
}

# 一键填写表单
form_helper.fill_complete_form(form_data)

# 提交表单
form_helper.submit_form()
```

## API 文档

### 1. 初始化

```python
helper = ApplicationMaterialsFormHelper(page)
```

**参数**:
- `page` (Page): Playwright Page对象

---

### 2. `navigate_to_form(student_id: str)`
导航到申请资料表单页面

**参数**:
- `student_id` (str): 学生ID，如 `XT1054826`

**示例**:
```python
helper.navigate_to_form('XT1054826')
```

---

### 3. `fill_complete_form(form_data: Dict)`
一键填写完整表单（推荐方法）

**参数**:
```python
form_data = {
    'personalInfo': {...},           # 个人基础信息（必填）
    'addressInfo': {...},            # 地址信息（可选）
    'educationHistory': [...],       # 教育经历（必填）
    'visaHistory': {...},            # 签证历史（必填）
    'languageScores': [...],         # 语言成绩（可选）
    'workExperience': [...],         # 工作经历（可选）
    'remarks': ''                    # 备注（可选）
}
```

**示例**:
```python
helper.fill_complete_form(form_data)
```

---

### 4. `fill_personal_info(personal_info: Dict)`
填写个人基础信息

**参数结构**:
```python
personal_info = {
    'firstName': 'Wei',              # 姓(拼音)，必填
    'lastName': 'Zhang',             # 名(拼音)，必填
    'birthday': '1995-05-15',        # 生日 YYYY-MM-DD，必填
    'gender': '男',                  # 性别('男'或'女')，必填
    'email': 'zhangwei@example.com', # 邮箱，必填
    'nationality': 'China',          # 国籍，可选
    'maritalStatus': '未婚',         # 婚姻状况，可选
    'passportNumber': 'E12345678',   # 护照号码，可选
    'phoneCountry': '+86',           # 电话国家代码，可选
    'phoneNumber': '13800138000',    # 电话号码，必填
}
```

**示例**:
```python
helper.fill_personal_info(personal_info)
```

---

### 5. `fill_address_info(address_info: Dict)`
填写地址信息

**参数结构**:
```python
address_info = {
    'chinaAddress': '北京市朝阳区建国路88号',  # 中国地址，可选
    'chinaZipCode': '100000',                   # 中国邮编，可选
    'abroadAddress': '123 Main Street, Sydney NSW 2000, Australia',  # 境外地址，可选
    'abroadZipCode': '2000',                    # 境外邮编，可选
}
```

**示例**:
```python
helper.fill_address_info(address_info)
```

---

### 6. `add_education_history(education: Dict)`
添加教育经历（可调用多次）

**参数结构**:
```python
education = {
    'degree': '本科',                           # 学历，必填
    'country': 'China',                         # 国家，必填
    'schoolName': 'Beijing University',         # 学校名称，必填
    'majorName': 'Computer Science',            # 专业名称，必填
    'gpa': '3.8/4.0',                          # GPA，可选
    'startDate': '2017-09',                     # 开始日期 YYYY-MM，必填
    'endDate': '2021-06',                       # 结束日期 YYYY-MM，可选
    'hasWithdrawal': False,                     # 退学经历(True/False)，可选
}
```

**示例**:
```python
helper.add_education_history(education1)
helper.add_education_history(education2)  # 可以添加多个
```

---

### 7. `fill_visa_history(visa_history: Dict)`
填写签证历史

**参数结构**:
```python
visa_history = {
    'hasCurrentVisa': False,        # 是否持有该国签证(True/False)，必填
    'hasRejection': False,          # 是否有拒签史(True/False)，必填
    'hasDeportation': False,        # 是否有驱逐记录(True/False)，必填
}
```

**示例**:
```python
helper.fill_visa_history(visa_history)
```

---

### 8. `add_language_score(language_score: Dict)`
添加语言考试成绩（可调用多次）

**参数结构**:
```python
language_score = {
    'testName': '雅思',              # 考试名称，必填（如'雅思','托福','PTE')
    'score': '7.5',                  # 成绩，必填
    'testDate': '2023-06-15',        # 考试日期 YYYY-MM-DD，必填
    'validityDate': '2025-06-15',    # 有效期 YYYY-MM-DD，可选
}
```

**示例**:
```python
helper.add_language_score(language_score)
```

---

### 9. `add_work_experience(work_experience: Dict)`
添加工作或实习经历（可调用多次）

**参数结构**:
```python
work_experience = {
    'company': 'Tech Company ABC',    # 公司名称，必填
    'position': 'Software Engineer',  # 职位，必填
    'startDate': '2022-09',           # 开始日期 YYYY-MM，必填
    'endDate': '2023-08',             # 结束日期 YYYY-MM，必填
    'description': 'Full-stack dev',  # 工作描述，可选
}
```

**示例**:
```python
helper.add_work_experience(work_experience)
```

---

### 10. `fill_remarks(remarks: str)`
填写备注

**参数**:
- `remarks` (str): 备注内容

**示例**:
```python
helper.fill_remarks('这是备注信息')
```

---

### 11. `submit_form()`
提交表单

**示例**:
```python
helper.submit_form()
```

---

### 12. `validate_form_data(form_data: Dict)`
验证表单数据

**示例**:
```python
helper.validate_form_data(form_data)
```

---

### 13. `get_form_errors() -> List[str]`
获取表单错误信息

**返回**:
- List[str]: 错误信息列表

**示例**:
```python
errors = helper.get_form_errors()
if errors:
    print(f"表单错误: {errors}")
```

---

### 14. `is_form_loaded() -> bool`
检查表单是否已加载

**返回**:
- bool: 表单是否加载完成

**示例**:
```python
if helper.is_form_loaded():
    print("表单已加载")
```

---

### 15. `reset_form()`
重置表单

**示例**:
```python
helper.reset_form()
```

---

### 16. `save_debug_info(filename_prefix: str = "debug")`
保存网页完整调试信息（HTML、控制台日志、元素信息、截图）

**参数**:
- `filename_prefix` (str): 文件名前缀，默认为 "debug"

**生成的文件**:
- `{prefix}_page.html` - 完整HTML内容
- `{prefix}_elements.json` - 所有交互控件信息（inputs、selects、buttons、labels等）
- `{prefix}_console.json` - 浏览器控制台日志
- `{prefix}_screenshot.png` - 页面截图

**示例**:
```python
# 在填写表单前保存调试信息
helper.save_debug_info("before_fill")

# 在遇到问题时保存调试信息
try:
    helper.fill_personal_info(personal_info)
except Exception as e:
    helper.save_debug_info("error_at_personal_info")
    raise
```

**elements.json 包含的信息**:
- 所有input元素：type、name、id、placeholder、value、是否可见、是否只读
- 所有select元素：name、id、options列表、选中状态
- 所有button元素：文本内容、name、id、是否可见、是否禁用
- 所有label元素：文本内容、for属性
- 所有textarea元素：name、id、placeholder、value
- 所有form元素：method、action、是否可见

**使用场景**:
1. 调试元素定位问题 - 查看所有可用元素及其属性
2. 分析页面结构 - 了解表单的完整结构
3. 排查错误 - 保存出错时的完整状态
4. 性能分析 - 检查控制台日志和错误

---

## 完整示例

### 示例1：在测试中使用（test_student.py）

```python
from common.ApplicationMaterialsFormHelper import ApplicationMaterialsFormHelper

def test_connect_browser(browser_page):
    # ... 前面的代码：登录、添加学生、上传文件等 ...

    # 初始化表单助手
    form_helper = ApplicationMaterialsFormHelper(new_page)

    # 准备表单数据
    form_data = {
        'personalInfo': {
            'firstName': 'Wei',
            'lastName': 'Zhang',
            'birthday': '1995-05-15',
            'gender': '男',
            'email': 'zhangwei@example.com',
            'nationality': 'China',
            'maritalStatus': '未婚',
            'passportNumber': 'E12345678',
            'phoneCountry': '+86',
            'phoneNumber': '13800138000',
        },
        'educationHistory': [
            {
                'degree': '本科',
                'country': 'China',
                'schoolName': 'Beijing University',
                'majorName': 'Computer Science',
                'gpa': '3.8/4.0',
                'startDate': '2017-09',
                'endDate': '2021-06',
                'hasWithdrawal': False,
            },
        ],
        'visaHistory': {
            'hasCurrentVisa': False,
            'hasRejection': False,
            'hasDeportation': False,
        },
    }

    # 一键填写表单
    form_helper.fill_complete_form(form_data)

    # 提交表单
    form_helper.submit_form()
```

### 示例2：分步填写（需要更多控制）

```python
form_helper = ApplicationMaterialsFormHelper(page)

# 步骤1：个人信息
form_helper.fill_personal_info({
    'firstName': 'John',
    'lastName': 'Doe',
    'birthday': '1998-03-20',
    'gender': '男',
    'email': 'john@example.com',
    'phoneNumber': '13900139000',
})

# 步骤2：教育经历
form_helper.add_education_history({
    'degree': '本科',
    'country': 'China',
    'schoolName': 'Tsinghua University',
    'majorName': 'Business Administration',
    'startDate': '2017-09',
    'endDate': '2021-06',
})

# 步骤3：签证历史
form_helper.fill_visa_history({
    'hasCurrentVisa': False,
    'hasRejection': False,
    'hasDeportation': False,
})

# 步骤4：提交
form_helper.submit_form()
```

## 日志输出

助手类会在执行各个操作时输出详细的日志，便于调试和跟踪：

```
2025-12-27 23:30:00 - INFO - ApplicationMaterialsFormHelper 已初始化
2025-12-27 23:30:01 - INFO - 开始一键填写完整表单...
2025-12-27 23:30:01 - INFO - 开始填写个人基础信息...
2025-12-27 23:30:01 - INFO - 已填写姓: Wei
2025-12-27 23:30:01 - INFO - 已填写名: Zhang
2025-12-27 23:30:02 - INFO - 已填写生日: 1995-05-15
...
2025-12-27 23:30:05 - INFO - 申请资料表单填写并提交完成！
```

## 最佳实践

### ✅ 推荐做法

1. **使用 `fill_complete_form()` 一键填写**
   ```python
   form_helper.fill_complete_form(form_data)
   ```
   - 简洁高效
   - 自动处理所有字段

2. **准备完整的表单数据**
   ```python
   form_data = {
       'personalInfo': {...},
       'educationHistory': [...],
       'visaHistory': {...},
   }
   ```

3. **检查表单错误再提交**
   ```python
   errors = form_helper.get_form_errors()
   if not errors:
       form_helper.submit_form()
   ```

4. **在异常情况下处理错误**
   ```python
   try:
       form_helper.fill_complete_form(form_data)
   except Exception as e:
       logger.error(f"表单填写失败: {e}")
   ```

### ❌ 应避免的做法

1. ❌ 忘记检查表单加载状态
2. ❌ 使用错误的日期格式（应为 YYYY-MM-DD 或 YYYY-MM）
3. ❌ 未处理可选字段导致异常
4. ❌ 不验证错误就直接提交
5. ❌ 忽略异常和错误日志

## 常见问题 (FAQ)

### Q1: 表单填写失败怎么办？

**A**:
1. 检查console日志了解具体错误位置
2. 使用 `get_form_errors()` 获取表单验证错误
3. 确保数据格式正确（特别是日期格式）
4. 验证选择器是否与最新的页面结构匹配

### Q2: 如何添加多个教育经历？

**A**: 调用多次 `add_education_history()` 方法：
```python
for education in education_list:
    form_helper.add_education_history(education)
```

### Q3: 可选字段能否不填写？

**A**: 是的，可选字段可以完全省略或设置为 `None`：
```python
form_data = {
    'personalInfo': {...},
    # 如果不需要，可以省略 addressInfo
    'educationHistory': [...],
    'visaHistory': {...},
}
```

### Q4: 日期格式有什么要求？

**A**:
- 完整日期使用格式：`YYYY-MM-DD`（如 `2023-06-15`）
- 仅月份日期使用格式：`YYYY-MM`（如 `2023-06`）

### Q5: 如何处理页面刷新或导航？

**A**: 每次导航后重新初始化助手类：
```python
form_helper = ApplicationMaterialsFormHelper(page)
```

## 技术细节

### 依赖项
- Playwright (sync_api)
- Python 3.7+

### 浏览器支持
- Chromium ✅
- Firefox ✅
- WebKit ✅

### 表单URL
```
https://test-open.xiaoxiedu.com/master/addinfo?step=3&id={studentId}
```

## 与 test_student.py 的集成

在现有的 `test_student.py` 中已经集成了此助手类：

1. ✅ 导入助手类
2. ✅ 初始化助手
3. ✅ 准备表单数据
4. ✅ 一键填写表单
5. ✅ 验证和提交

详见 `test_case/test_student.py` 中的代码注释部分。

## 更新日志

### v1.0.0 (2025-12-27)
- 初始版本发布
- 支持完整的申请资料表单填写
- 包含所有主要方法和验证功能
- 详细的日志记录和错误处理

## 许可证

MIT License
