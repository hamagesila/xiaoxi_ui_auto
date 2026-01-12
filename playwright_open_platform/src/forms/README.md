# ApplicationMaterialsFormHelper - 申请资料表单自动化填写工具

## 概述

`ApplicationMaterialsFormHelper` 是一个强大的Playwright表单自动化辅助类，用于自动填写小希留学平台第三步"提交申请资料"的完整表单。该工具提供了一套完整的API来处理表单的各个部分，支持从简单的字段填写到复杂的多步骤表单操作。

## 功能特点

✨ **核心特性**：
- 🎯 一键填写完整表单 (`fillCompleteForm()`)
- 📝 分段填写支持 (个人信息、教育经历、签证历史等)
- ✅ 内置表单验证和错误检测
- 📁 文件上传支持
- 🔍 表单状态检查和错误获取
- 📋 完整的类型定义（TypeScript）
- 🛡️ 异常处理和日志记录

## 安装和导入

### 方式1：直接导入

```typescript
import { ApplicationMaterialsFormHelper } from '../src/forms/ApplicationMaterialsFormHelper';
```

### 方式2：使用索引文件（推荐）

```typescript
import { ApplicationMaterialsFormHelper, type ApplicationMaterialsData } from '../src/forms';
```

## 快速开始

### 基础用法

```typescript
import { test } from '@playwright/test';
import { ApplicationMaterialsFormHelper } from '../src/forms';

test('填写申请资料表单', async ({ page }) => {
  const helper = new ApplicationMaterialsFormHelper(page);

  // 导航到表单
  await helper.navigateToForm('XT1054826');

  // 准备数据
  const data = {
    personalInfo: {
      firstName: 'Wei',
      lastName: 'Zhang',
      birthday: '1995-05-15',
      gender: '男',
      email: 'zhangwei@example.com',
      phoneNumber: '13800138000',
    },
    educationHistory: [
      {
        degree: '本科',
        country: 'China',
        schoolName: 'Beijing University',
        majorName: 'Computer Science',
        startDate: '2017-09',
        endDate: '2021-06',
      },
    ],
    visaHistory: {
      hasCurrentVisa: false,
      hasRejection: false,
      hasDeportation: false,
    },
  };

  // 一键填写表单
  await helper.fillCompleteForm(data);

  // 提交表单
  await helper.submitForm();
});
```

## API 文档

### 初始化

```typescript
const helper = new ApplicationMaterialsFormHelper(page);
```

### 主要方法

#### 1. `navigateToForm(studentId: string): Promise<void>`
导航到申请资料表单页面。

**参数**:
- `studentId` (string): 学生ID，格式如：XT1054826

**示例**:
```typescript
await helper.navigateToForm('XT1054826');
```

#### 2. `fillCompleteForm(data: ApplicationMaterialsData): Promise<void>`
一键填写完整表单（推荐方法）。

**参数**:
- `data` (ApplicationMaterialsData): 包含所有表单字段的对象

**示例**:
```typescript
await helper.fillCompleteForm({
  personalInfo: { /* ... */ },
  educationHistory: [ /* ... */ ],
  visaHistory: { /* ... */ },
});
```

#### 3. `fillPersonalInfo(info: PersonalInfo): Promise<void>`
填写个人基础信息部分。

**参数**:
```typescript
interface PersonalInfo {
  firstName: string;           // 必填：姓(拼音)
  lastName: string;            // 必填：名(拼音)
  birthday: string;            // 必填：生日 (YYYY-MM-DD)
  gender: '男' | '女';         // 必填：性别
  email: string;               // 必填：邮箱
  nationality?: string;        // 可选：国籍
  maritalStatus?: '未婚' | '已婚' | '其他' | '离婚'; // 可选：婚姻状况
  passportNumber?: string;     // 可选：护照号码
  phoneCountry?: string;       // 可选：电话国家代码
  phoneNumber: string;         // 必填：电话号码
}
```

#### 4. `fillAddressInfo(info: AddressInfo): Promise<void>`
填写地址信息。

**参数**:
```typescript
interface AddressInfo {
  chinaAddress?: string;       // 可选：中国大陆地址
  chinaZipCode?: string;       // 可选：中国邮编
  abroadAddress?: string;      // 可选：境外地址
  abroadZipCode?: string;      // 可选：境外邮编
}
```

#### 5. `addEducationHistory(education: EducationHistory): Promise<void>`
添加教育经历（可调用多次添加多个经历）。

**参数**:
```typescript
interface EducationHistory {
  degree: '高中' | '专科' | '本科' | '硕士' | '博士' | '其他'; // 必填
  country: string;             // 必填
  schoolName: string;          // 必填
  majorName: string;           // 必填
  gpa?: string;               // 可选
  startDate: string;           // 必填 (YYYY-MM)
  endDate?: string;            // 可选 (YYYY-MM)
  hasWithdrawal?: boolean;     // 可选
}
```

#### 6. `fillVisaHistory(visa: VisaHistory): Promise<void>`
填写签证历史。

**参数**:
```typescript
interface VisaHistory {
  hasCurrentVisa: boolean;     // 必填：是否持有该国签证
  hasRejection: boolean;       // 必填：是否有拒签史
  hasDeportation: boolean;     // 必填：是否有驱逐记录
}
```

#### 7. `addLanguageScore(score: LanguageScore): Promise<void>`
添加语言考试成绩（可调用多次添加多个成绩）。

**参数**:
```typescript
interface LanguageScore {
  testName: string;            // 考试名称 (雅思、托福等)
  score: string;               // 成绩
  testDate: string;            // 考试日期
  validityDate?: string;       // 有效期
}
```

#### 8. `addWorkExperience(work: WorkExperience): Promise<void>`
添加工作经历（可调用多次添加多个经历）。

**参数**:
```typescript
interface WorkExperience {
  company: string;             // 公司名称
  position: string;            // 职位
  startDate: string;           // 开始日期
  endDate: string;             // 结束日期
  description?: string;        // 工作描述
}
```

#### 9. `fillRemarks(remarks: string): Promise<void>`
填写备注信息。

**参数**:
- `remarks` (string): 备注内容

#### 10. `uploadFiles(files: ApplicationFiles): Promise<void>`
上传申请材料文件。

**参数**:
```typescript
interface ApplicationFiles {
  authenticationStatement?: string;  // 材料真实性声明
  diploma?: string;                  // 学位证/毕业证
  transcript?: string;               // 成绩单
  visaPage?: string;                // 签证页
  documents?: string;               // 其他文件
  languageScore?: string;           // 语言成绩证明
  passport?: string;                // 护照
  courseDescription?: string;       // 课程描述
  others?: string;                  // 其他附件
}
```

#### 11. `submitForm(): Promise<void>`
提交表单。

```typescript
await helper.submitForm();
```

#### 12. `validateFormData(data: ApplicationMaterialsData): Promise<void>`
验证表单数据。

#### 13. `getFormErrors(): Promise<string[]>`
获取表单错误信息。

```typescript
const errors = await helper.getFormErrors();
if (errors.length > 0) {
  console.log('表单错误:', errors);
}
```

#### 14. `isFormLoaded(): Promise<boolean>`
检查表单是否已加载。

```typescript
const isLoaded = await helper.isFormLoaded();
```

#### 15. `getStudentId(): Promise<string>`
获取当前页面的学生ID。

```typescript
const studentId = await helper.getStudentId();
```

#### 16. `resetForm(): Promise<void>`
重置表单。

```typescript
await helper.resetForm();
```

## 完整示例

### 示例1：填写完整表单

```typescript
import { test } from '@playwright/test';
import { ApplicationMaterialsFormHelper, type ApplicationMaterialsData } from '../src/forms';

test('完整表单填写示例', async ({ page }) => {
  const helper = new ApplicationMaterialsFormHelper(page);
  await helper.navigateToForm('XT1054826');

  const data: ApplicationMaterialsData = {
    personalInfo: {
      firstName: 'Wei',
      lastName: 'Zhang',
      birthday: '1995-05-15',
      gender: '男',
      email: 'zhangwei@example.com',
      nationality: 'China',
      maritalStatus: '未婚',
      passportNumber: 'E12345678',
      phoneCountry: '+86',
      phoneNumber: '13800138000',
    },
    addressInfo: {
      chinaAddress: '北京市朝阳区建国路88号',
      chinaZipCode: '100000',
      abroadAddress: '123 Main Street, Sydney NSW 2000, Australia',
      abroadZipCode: '2000',
    },
    educationHistory: [
      {
        degree: '本科',
        country: 'China',
        schoolName: 'Beijing University',
        majorName: 'Computer Science',
        gpa: '3.8/4.0',
        startDate: '2017-09',
        endDate: '2021-06',
        hasWithdrawal: false,
      },
    ],
    visaHistory: {
      hasCurrentVisa: false,
      hasRejection: false,
      hasDeportation: false,
    },
    languageScores: [
      {
        testName: '雅思',
        score: '7.5',
        testDate: '2023-06-15',
        validityDate: '2025-06-15',
      },
    ],
    remarks: 'Student is ready to start immediately.',
  };

  await helper.fillCompleteForm(data);
  await helper.submitForm();
});
```

### 示例2：分步骤填写

```typescript
test('分步骤填写示例', async ({ page }) => {
  const helper = new ApplicationMaterialsFormHelper(page);
  await helper.navigateToForm('XT1054826');

  // 步骤1：个人信息
  await helper.fillPersonalInfo({
    firstName: 'John',
    lastName: 'Doe',
    birthday: '1998-03-20',
    gender: '男',
    email: 'john@example.com',
    phoneNumber: '13900139000',
  });

  // 步骤2：教育经历
  await helper.addEducationHistory({
    degree: '本科',
    country: 'China',
    schoolName: 'Tsinghua University',
    majorName: 'Business Administration',
    startDate: '2017-09',
    endDate: '2021-06',
  });

  // 步骤3：签证历史
  await helper.fillVisaHistory({
    hasCurrentVisa: false,
    hasRejection: false,
    hasDeportation: false,
  });

  // 步骤4：提交
  await helper.submitForm();
});
```

### 示例3：数据驱动测试

```typescript
test.describe('数据驱动测试', () => {
  const datasets = [
    {
      name: '中国学生',
      data: { /* ... */ }
    },
    {
      name: '英国学生',
      data: { /* ... */ }
    }
  ];

  datasets.forEach(dataset => {
    test(`测试: ${dataset.name}`, async ({ page }) => {
      const helper = new ApplicationMaterialsFormHelper(page);
      await helper.navigateToForm('XT1054826');
      await helper.fillCompleteForm(dataset.data);
      await helper.submitForm();
    });
  });
});
```

## 最佳实践

### 1. 使用类型定义确保数据正确

```typescript
import { type ApplicationMaterialsData } from '../src/forms';

const data: ApplicationMaterialsData = {
  // TypeScript会检查字段是否正确
  personalInfo: { /* ... */ },
};
```

### 2. 检查表单加载状态

```typescript
await helper.navigateToForm('XT1054826');
const isLoaded = await helper.isFormLoaded();
if (!isLoaded) {
  throw new Error('表单未能正确加载');
}
```

### 3. 验证错误并处理

```typescript
const errors = await helper.getFormErrors();
if (errors.length > 0) {
  console.error('表单包含错误:', errors);
  // 处理错误...
}
```

### 4. 使用日志追踪执行过程

Helper类在执行各个操作时会输出console日志，便于调试：
- 填写个人信息：`开始填写个人基础信息...`
- 添加教育经历：`添加教育经历: Beijing University`
- 填写备注：`备注填写完成`
- 提交表单：`提交表单...`

## 常见问题

### Q: 如何处理表单填写失败？
A: Helper类会输出console日志。如果某个字段填写失败，可以：
1. 检查console日志了解具体位置
2. 使用`getFormErrors()`获取表单验证错误
3. 确保数据格式正确（特别是日期格式YYYY-MM-DD）

### Q: 如何处理可选字段？
A: 可选字段可以不填写。例如，如果不需要填写地址信息，可以省略`addressInfo`字段。

### Q: 支持添加多个教育经历吗？
A: 是的，可以多次调用`addEducationHistory()`：
```typescript
await helper.addEducationHistory(education1);
await helper.addEducationHistory(education2);
await helper.addEducationHistory(education3);
```

### Q: 如何上传文件？
A: 使用`uploadFiles()`方法并传递文件路径：
```typescript
await helper.uploadFiles({
  diploma: '/path/to/diploma.pdf',
  transcript: '/path/to/transcript.pdf',
});
```

### Q: 表单不同学生ID的URL结构是否相同？
A: 是的，使用`navigateToForm(studentId)`自动构造正确的URL：
```
https://test-open.xiaoxiedu.com/master/addinfo?step=3&id={studentId}
```

## 故障排查

### 问题：表单元素找不到

**原因**：
- 选择器可能因页面更新而失效
- 表单可能还未加载完全

**解决方案**：
```typescript
// 确保表单已加载
const isLoaded = await helper.isFormLoaded();

// 检查页面内容
await page.waitForLoadState('networkidle');
```

### 问题：日期填写失败

**原因**：日期格式可能不正确

**解决方案**：
- 使用YYYY-MM-DD格式（例如：2023-06-15）
- 用YYYY-MM格式表示仅有月份的日期（例如：2023-06）

### 问题：选择下拉选项失败

**原因**：选项值可能与显示文本不同

**解决方案**：
- 使用正确的选项值（例如：'本科' 而不是 'Bachelor')
- 检查表单HTML确认正确的选项值

## 技术细节

### 依赖项
- Playwright (>=1.40.0)
- TypeScript (>=4.0)

### 浏览器支持
- Chromium ✅
- Firefox ✅
- WebKit ✅

### 页面导航URL
```
https://test-open.xiaoxiedu.com/master/addinfo?step=3&id={studentId}
```

## 更新日志

### v1.0.0 (2025-12-27)
- 初始版本发布
- 支持完整的申请资料表单填写
- 包含所有主要方法和验证功能

## 贡献和反馈

如有问题或建议，请提交反馈。

## 许可证

MIT License
