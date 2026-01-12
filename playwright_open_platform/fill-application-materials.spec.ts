import { test, expect, Page } from '@playwright/test';

/**
 * 申请资料表单填写测试
 * 涵盖小希留学平台第三步"提交申请资料"的完整表单填写流程
 */

class ApplicationMaterialsForm {
  private page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  /**
   * 导航到表单页面
   */
  async navigateToForm(studentId: string) {
    await this.page.goto(`https://test-open.xiaoxiedu.com/master/addinfo?step=3&id=${studentId}`);
    await this.page.waitForLoadState('networkidle');
  }

  /**
   * 填写个人基础信息
   */
  async fillPersonalInfo(data: {
    firstName: string;
    lastName: string;
    birthday: string;
    gender: '男' | '女';
    email: string;
    nationality?: string;
    maritalStatus?: '未婚' | '已婚' | '其他' | '离婚';
    passportNumber?: string;
    phoneCountry?: string;
    phoneNumber: string;
  }) {
    // 姓(拼音)
    await this.page.fill('input[placeholder*="姓"]', data.firstName);

    // 名(拼音)
    await this.page.fill('input[placeholder*="名"]', data.lastName);

    // 生日
    await this.page.fill('input[type="date"]', data.birthday);

    // 性别
    const genderLabel = this.page.locator(`label:has-text("${data.gender}")`).first();
    await genderLabel.click();

    // 邮箱
    await this.page.fill('input[type="email"]', data.email);

    // 国籍（如果指定）
    if (data.nationality) {
      const nationalitySelect = this.page.locator('select:nth-of-type(1)');
      await nationalitySelect.selectOption(data.nationality);
    }

    // 婚姻状况（如果指定）
    if (data.maritalStatus) {
      const maritalLabel = this.page.locator(`label:has-text("${data.maritalStatus}")`);
      await maritalLabel.click();
    }

    // 护照号码（如果提供）
    if (data.passportNumber) {
      const passportInput = this.page.locator('input[placeholder*="护照"]');
      await passportInput.fill(data.passportNumber);
    }

    // 手机号国家代码（如果指定）
    if (data.phoneCountry) {
      const phoneCountrySelect = this.page.locator('select:nth-of-type(2)');
      await phoneCountrySelect.selectOption(data.phoneCountry);
    }

    // 手机号
    const phoneInput = this.page.locator('input[type="tel"]');
    await phoneInput.fill(data.phoneNumber);
  }

  /**
   * 填写地址信息
   */
  async fillAddressInfo(data: {
    chinaAddress?: string;
    chinaZipCode?: string;
    abroadAddress?: string;
    abroadZipCode?: string;
  }) {
    if (data.chinaAddress) {
      const chinaAddressInput = this.page.locator('textarea').nth(0);
      await chinaAddressInput.fill(data.chinaAddress);
    }

    if (data.chinaZipCode) {
      const chinaZipInput = this.page.locator('input[placeholder*="邮编"]').nth(0);
      await chinaZipInput.fill(data.chinaZipCode);
    }

    if (data.abroadAddress) {
      const abroadAddressInput = this.page.locator('textarea').nth(1);
      await abroadAddressInput.fill(data.abroadAddress);
    }

    if (data.abroadZipCode) {
      const abroadZipInput = this.page.locator('input[placeholder*="邮编"]').nth(1);
      await abroadZipInput.fill(data.abroadZipCode);
    }
  }

  /**
   * 添加教育经历
   */
  async addEducationHistory(data: {
    degree: '高中' | '专科' | '本科' | '硕士' | '博士' | '其他';
    country: string;
    schoolName: string;
    majorName: string;
    gpa?: string;
    startDate: string;
    endDate?: string;
    hasWithdrawal?: boolean;
  }) {
    // 点击添加教育经历按钮
    const addButton = this.page.locator('button:has-text("添加教育经历")');
    await addButton.click();
    await this.page.waitForTimeout(500);

    // 获取最后一个教育经历的容器
    const educationSection = this.page.locator('[class*="education"]').last();

    // 学历
    const degreeSelect = educationSection.locator('select').nth(0);
    await degreeSelect.selectOption(data.degree);

    // 国家
    const countrySelect = educationSection.locator('select').nth(1);
    await countrySelect.selectOption(data.country);

    // 学校名称
    const schoolInput = educationSection.locator('input[placeholder*="学校"]');
    await schoolInput.fill(data.schoolName);

    // 专业
    const majorInput = educationSection.locator('input[placeholder*="专业"]');
    await majorInput.fill(data.majorName);

    // GPA（如果提供）
    if (data.gpa) {
      const gpaInput = educationSection.locator('input[placeholder*="GPA"]');
      await gpaInput.fill(data.gpa);
    }

    // 起始日期
    const dateInputs = educationSection.locator('input[type="date"]');
    await dateInputs.nth(0).fill(data.startDate);

    // 结束日期（如果提供）
    if (data.endDate) {
      await dateInputs.nth(1).fill(data.endDate);
    }

    // 是否有退学/开除经历
    if (data.hasWithdrawal !== undefined) {
      const withdrawalLabel = this.page.locator(`label:has-text("${data.hasWithdrawal ? '是' : '否'}")`);
      await withdrawalLabel.click();
    }
  }

  /**
   * 上传文件
   */
  async uploadFiles(files: {
    authenticationStatement?: string;
    diploma?: string;
    transcript?: string;
    visaPage?: string;
    documents?: string;
    languageScore?: string;
    passport?: string;
    courseDescription?: string;
    others?: string;
  }) {
    const uploadButtons = this.page.locator('button:has-text("点击上传")');
    const uploadCount = await uploadButtons.count();

    if (files.authenticationStatement) {
      await this.page.setInputFiles('input[name="authenticationStatement"]', files.authenticationStatement);
    }

    if (files.diploma) {
      await this.page.setInputFiles('input[name="diploma"]', files.diploma);
    }

    if (files.transcript) {
      await this.page.setInputFiles('input[name="transcript"]', files.transcript);
    }

    if (files.visaPage) {
      await this.page.setInputFiles('input[name="visaPage"]', files.visaPage);
    }

    if (files.documents) {
      await this.page.setInputFiles('input[name="documents"]', files.documents);
    }

    if (files.languageScore) {
      await this.page.setInputFiles('input[name="languageScore"]', files.languageScore);
    }

    if (files.passport) {
      await this.page.setInputFiles('input[name="passport"]', files.passport);
    }

    if (files.courseDescription) {
      await this.page.setInputFiles('input[name="courseDescription"]', files.courseDescription);
    }

    if (files.others) {
      await this.page.setInputFiles('input[name="others"]', files.others);
    }
  }

  /**
   * 填写签证历史
   */
  async fillVisaHistory(data: {
    hasCurrentVisa: boolean;
    hasRejection: boolean;
    hasDeportation: boolean;
  }) {
    // 是否持有或曾拥有该国签证
    const visaLabel = this.page.locator(`label:has-text("${data.hasCurrentVisa ? '是' : '否'}")`).nth(0);
    await visaLabel.click();

    // 是否有拒签史
    const rejectionLabel = this.page.locator(`label:has-text("${data.hasRejection ? '是' : '否'}")`).nth(1);
    await rejectionLabel.click();

    // 是否有驱逐记录
    const deportationLabel = this.page.locator(`label:has-text("${data.hasDeportation ? '是' : '否'}")`).nth(2);
    await deportationLabel.click();
  }

  /**
   * 添加工作或实习经历
   */
  async addWorkExperience(data: {
    company: string;
    position: string;
    startDate: string;
    endDate: string;
    description?: string;
  }) {
    // 点击添加工作经历按钮
    const addButton = this.page.locator('button:has-text("添加"):nth-of-type(2)');
    await addButton.click();
    await this.page.waitForTimeout(500);

    // 公司名称
    await this.page.fill('input[placeholder*="公司"]', data.company);

    // 职位
    await this.page.fill('input[placeholder*="职位"]', data.position);

    // 起始日期
    const dateInputs = this.page.locator('input[type="date"]');
    await dateInputs.nth(0).fill(data.startDate);

    // 结束日期
    await dateInputs.nth(1).fill(data.endDate);

    // 工作描述（如果提供）
    if (data.description) {
      const descriptionInput = this.page.locator('textarea[placeholder*="描述"]');
      await descriptionInput.fill(data.description);
    }
  }

  /**
   * 添加语言考试成绩
   */
  async addLanguageScore(data: {
    testName: '雅思' | '托福' | 'PTE' | 'A-LEVEL' | 'IB' | 'AP';
    score: string;
    testDate: string;
    validityDate?: string;
  }) {
    const addButton = this.page.locator('button:has-text("添加"):nth-of-type(1)');
    await addButton.click();
    await this.page.waitForTimeout(500);

    // 考试名称
    const testSelect = this.page.locator('select[name*="testName"]');
    await testSelect.selectOption(data.testName);

    // 成绩
    await this.page.fill('input[placeholder*="成绩"]', data.score);

    // 考试日期
    const dateInputs = this.page.locator('input[type="date"]');
    await dateInputs.fill(data.testDate);

    // 有效期（如果提供）
    if (data.validityDate) {
      await this.page.fill('input[placeholder*="有效期"]', data.validityDate);
    }
  }

  /**
   * 填写备注
   */
  async fillRemarks(remarks: string) {
    const remarksInput = this.page.locator('textarea[placeholder*="备注"]');
    await remarksInput.fill(remarks);
  }

  /**
   * 提交表单
   */
  async submitForm() {
    // 点击提交按钮
    const submitButton = this.page.locator('button:has-text("确定提交")');
    await submitButton.click();

    // 等待确认对话框
    await this.page.waitForTimeout(500);

    // 点击确认
    const confirmButton = this.page.locator('button:has-text("确认")').last();
    await confirmButton.click();

    // 等待提交完成
    await this.page.waitForURL('**/master/addinfo**');
  }

  /**
   * 转给学生填写
   */
  async transferToStudent() {
    const transferButton = this.page.locator('button:has-text("转给学生填写")');
    await transferButton.click();

    // 复制链接
    const copyButton = this.page.locator('button:has-text("复制")');
    await copyButton.click();

    // 点击确定
    const confirmButton = this.page.locator('button:has-text("确定")').last();
    await confirmButton.click();
  }
}

/**
 * 测试用例：完整填写申请资料表单
 */
test.describe('申请资料表单', () => {
  let form: ApplicationMaterialsForm;

  test.beforeEach(async ({ page }) => {
    form = new ApplicationMaterialsForm(page);
    // 这里假设已经登录
    await form.navigateToForm('XT1054826');
  });

  test('应该成功填写并提交申请资料表单', async ({ page }) => {
    // 填写个人基础信息
    await form.fillPersonalInfo({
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
    });

    // 填写地址信息
    await form.fillAddressInfo({
      chinaAddress: '北京市朝阳区建国路88号',
      chinaZipCode: '100000',
      abroadAddress: '123 Main Street, Sydney NSW 2000, Australia',
      abroadZipCode: '2000',
    });

    // 添加教育经历
    await form.addEducationHistory({
      degree: '本科',
      country: 'China',
      schoolName: 'Beijing University',
      majorName: 'Computer Science',
      gpa: '3.8/4.0',
      startDate: '2017-09',
      endDate: '2021-06',
      hasWithdrawal: false,
    });

    // 添加第二个教育经历
    await form.addEducationHistory({
      degree: '硕士',
      country: 'United Kingdom',
      schoolName: 'University of Manchester',
      majorName: 'Master of Science in Computer Science',
      gpa: '3.7/4.0',
      startDate: '2021-09',
      endDate: '2022-08',
      hasWithdrawal: false,
    });

    // 填写签证历史
    await form.fillVisaHistory({
      hasCurrentVisa: false,
      hasRejection: false,
      hasDeportation: false,
    });

    // 添加工作经历
    await form.addWorkExperience({
      company: 'Tech Company ABC',
      position: 'Software Engineer Intern',
      startDate: '2022-09',
      endDate: '2023-08',
      description: 'Worked on full-stack development projects using React and Node.js',
    });

    // 添加语言成绩
    await form.addLanguageScore({
      testName: '雅思',
      score: '7.5',
      testDate: '2023-06',
      validityDate: '2025-06',
    });

    // 填写备注
    await form.fillRemarks('Additional information: Student is ready to start the program immediately after receiving the offer.');

    // 验证表单内容
    expect(page.locator('input[placeholder*="邮箱"]')).toHaveValue('zhangwei@example.com');

    // 提交表单
    await form.submitForm();

    // 验证提交成功
    await expect(page).toHaveURL(/.*master\/addinfo.*/);
  });

  test('应该能够填写部分表单字段', async ({ page }) => {
    // 只填写必填字段
    await form.fillPersonalInfo({
      firstName: 'John',
      lastName: 'Doe',
      birthday: '1998-03-20',
      gender: '男',
      email: 'john@example.com',
      phoneCountry: '+86',
      phoneNumber: '13900139000',
    });

    await form.fillVisaHistory({
      hasCurrentVisa: false,
      hasRejection: false,
      hasDeportation: false,
    });

    // 验证可以跳过可选字段
    const addressInput = page.locator('textarea[placeholder*="地址"]');
    const addressVisible = await addressInput.isVisible();
    expect(addressVisible).toBeTruthy();
  });

  test('应该能够转给学生填写', async ({ page }) => {
    // 仅填写必要信息
    await form.fillPersonalInfo({
      firstName: 'Test',
      lastName: 'Student',
      birthday: '2000-01-01',
      gender: '女',
      email: 'test@example.com',
      phoneCountry: '+86',
      phoneNumber: '13800000000',
    });

    // 转给学生填写
    await form.transferToStudent();

    // 验证转给学生成功
    const copySuccess = page.locator('text=复制成功');
    await expect(copySuccess).toBeVisible({ timeout: 5000 });
  });
});

/**
 * 数据驱动测试：使用多组测试数据
 */
test.describe('申请资料表单 - 数据驱动', () => {
  const testDatasets = [
    {
      name: '中国学生 - 澳洲申请',
      personalInfo: {
        firstName: 'Wei',
        lastName: 'Zhang',
        birthday: '1995-05-15',
        gender: '男' as const,
        email: 'zhang.wei@example.com',
        nationality: 'China',
        phoneCountry: '+86',
        phoneNumber: '13800138000',
      },
      education: {
        degree: '本科' as const,
        country: 'China',
        schoolName: 'Tsinghua University',
        majorName: 'Business Administration',
        gpa: '3.5/4.0',
        startDate: '2017-09',
        endDate: '2021-06',
      },
    },
    {
      name: '英国学生 - 美国申请',
      personalInfo: {
        firstName: 'James',
        lastName: 'Smith',
        birthday: '1997-08-22',
        gender: '男' as const,
        email: 'james.smith@example.com',
        nationality: 'Other',
        phoneCountry: '+44',
        phoneNumber: '7911123456',
      },
      education: {
        degree: '本科' as const,
        country: 'United Kingdom',
        schoolName: 'University of Oxford',
        majorName: 'Philosophy and Economics',
        gpa: '3.9/4.0',
        startDate: '2016-09',
        endDate: '2020-06',
      },
    },
  ];

  testDatasets.forEach((dataset) => {
    test(`${dataset.name}`, async ({ page }) => {
      const form = new ApplicationMaterialsForm(page);
      await form.navigateToForm('XT1054826');

      // 填写个人信息
      await form.fillPersonalInfo(dataset.personalInfo);

      // 添加教育经历
      await form.addEducationHistory({
        ...dataset.education,
        hasWithdrawal: false,
      });

      // 填写签证历史
      await form.fillVisaHistory({
        hasCurrentVisa: false,
        hasRejection: false,
        hasDeportation: false,
      });

      // 验证邮箱已填写
      expect(page.locator('input[type="email"]')).toHaveValue(dataset.personalInfo.email);
    });
  });
});
