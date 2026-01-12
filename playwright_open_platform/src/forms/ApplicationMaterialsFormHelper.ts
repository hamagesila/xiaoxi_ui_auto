/**
 * 申请资料表单填写辅助类
 * 用于小希留学平台第三步"提交申请资料"的自动化填写
 *
 * 使用示例：
 * const helper = new ApplicationMaterialsFormHelper(page);
 * await helper.fillCompleteForm(studentData);
 * await helper.submitForm();
 */

import { Page, expect } from '@playwright/test';

export interface PersonalInfo {
  firstName: string;
  lastName: string;
  birthday: string; // YYYY-MM-DD格式
  gender: '男' | '女';
  email: string;
  nationality?: string;
  maritalStatus?: '未婚' | '已婚' | '其他' | '离婚';
  passportNumber?: string;
  phoneCountry?: string;
  phoneNumber: string;
}

export interface AddressInfo {
  chinaAddress?: string;
  chinaZipCode?: string;
  abroadAddress?: string;
  abroadZipCode?: string;
}

export interface EducationHistory {
  degree: '高中' | '专科' | '本科' | '硕士' | '博士' | '其他';
  country: string;
  schoolName: string;
  majorName: string;
  gpa?: string;
  startDate: string; // YYYY-MM格式
  endDate?: string;
  hasWithdrawal?: boolean;
}

export interface VisaHistory {
  hasCurrentVisa: boolean;
  hasRejection: boolean;
  hasDeportation: boolean;
}

export interface LanguageScore {
  testName: string;
  score: string;
  testDate: string;
  validityDate?: string;
}

export interface WorkExperience {
  company: string;
  position: string;
  startDate: string;
  endDate: string;
  description?: string;
}

export interface ApplicationMaterialsData {
  personalInfo: PersonalInfo;
  addressInfo?: AddressInfo;
  educationHistory: EducationHistory[];
  visaHistory: VisaHistory;
  languageScores?: LanguageScore[];
  workExperience?: WorkExperience[];
  remarks?: string;
  files?: ApplicationFiles;
}

export interface ApplicationFiles {
  authenticationStatement?: string;
  diploma?: string;
  transcript?: string;
  visaPage?: string;
  documents?: string;
  languageScore?: string;
  passport?: string;
  courseDescription?: string;
  others?: string;
}

export class ApplicationMaterialsFormHelper {
  private page: Page;
  private readonly baseUrl = 'https://test-open.xiaoxiedu.com';

  constructor(page: Page) {
    this.page = page;
  }

  /**
   * 导航到表单页面
   */
  async navigateToForm(studentId: string): Promise<void> {
    await this.page.goto(`${this.baseUrl}/master/addinfo?step=3&id=${studentId}`);
    await this.page.waitForLoadState('networkidle');
  }

  /**
   * 一键填写完整表单
   */
  async fillCompleteForm(data: ApplicationMaterialsData): Promise<void> {
    // 填写个人信息
    await this.fillPersonalInfo(data.personalInfo);

    // 填写地址信息（如果有）
    if (data.addressInfo) {
      await this.fillAddressInfo(data.addressInfo);
    }

    // 添加教育经历
    for (const education of data.educationHistory) {
      await this.addEducationHistory(education);
    }

    // 填写签证历史
    await this.fillVisaHistory(data.visaHistory);

    // 添加语言成绩（如果有）
    if (data.languageScores) {
      for (const score of data.languageScores) {
        await this.addLanguageScore(score);
      }
    }

    // 添加工作经历（如果有）
    if (data.workExperience) {
      for (const work of data.workExperience) {
        await this.addWorkExperience(work);
      }
    }

    // 填写备注（如果有）
    if (data.remarks) {
      await this.fillRemarks(data.remarks);
    }

    // 上传文件（如果有）
    if (data.files) {
      await this.uploadFiles(data.files);
    }
  }

  /**
   * 填写个人基础信息
   */
  async fillPersonalInfo(info: PersonalInfo): Promise<void> {
    console.log('开始填写个人基础信息...');

    // 姓(拼音)
    const firstNameInput = this.page.locator('input[placeholder*="姓"]').first();
    await firstNameInput.fill(info.firstName);

    // 名(拼音)
    const lastNameInput = this.page.locator('input[placeholder*="名"]').first();
    await lastNameInput.fill(info.lastName);

    // 生日
    const birthdayInput = this.page.locator('input[type="date"]').first();
    await birthdayInput.fill(info.birthday);

    // 性别
    const genderLabel = this.page.locator(`label:has-text("${info.gender}")`).first();
    await genderLabel.click();

    // 邮箱
    const emailInput = this.page.locator('input[type="email"]').first();
    await emailInput.fill(info.email);

    // 国籍（如果指定）
    if (info.nationality) {
      const nationalitySelect = this.page.locator('select').nth(0);
      await nationalitySelect.selectOption(info.nationality);
    }

    // 婚姻状况（如果指定）
    if (info.maritalStatus) {
      const maritalLabel = this.page.locator(`label:has-text("${info.maritalStatus}")`);
      await maritalLabel.click();
    }

    // 护照号码（如果提供）
    if (info.passportNumber) {
      const passportInput = this.page.locator('input[placeholder*="护照"]').first();
      await passportInput.fill(info.passportNumber);
    }

    // 手机号
    const phoneNumber = info.phoneCountry ? info.phoneNumber : info.phoneNumber;
    const phoneInput = this.page.locator('input[type="tel"]').first();
    await phoneInput.fill(phoneNumber);

    console.log('个人基础信息填写完成');
  }

  /**
   * 填写地址信息
   */
  async fillAddressInfo(info: AddressInfo): Promise<void> {
    console.log('开始填写地址信息...');

    if (info.chinaAddress) {
      const chinaAddressInput = this.page.locator('textarea').nth(0);
      await chinaAddressInput.fill(info.chinaAddress);
    }

    if (info.chinaZipCode) {
      const chinaZipInputs = this.page.locator('input[placeholder*="邮编"]');
      await chinaZipInputs.nth(0).fill(info.chinaZipCode);
    }

    if (info.abroadAddress) {
      const abroadAddressInput = this.page.locator('textarea').nth(1);
      await abroadAddressInput.fill(info.abroadAddress);
    }

    if (info.abroadZipCode) {
      const abroadZipInputs = this.page.locator('input[placeholder*="邮编"]');
      await abroadZipInputs.nth(1).fill(info.abroadZipCode);
    }

    console.log('地址信息填写完成');
  }

  /**
   * 添加教育经历
   */
  async addEducationHistory(education: EducationHistory): Promise<void> {
    console.log(`添加教育经历: ${education.schoolName}`);

    // 点击添加按钮
    const addButton = this.page.locator('button:has-text("添加教育经历")');
    await addButton.click();
    await this.page.waitForTimeout(300);

    // 学历
    const degreeSelect = this.page.locator('select').nth(1);
    await degreeSelect.selectOption(education.degree);

    // 国家
    const countrySelect = this.page.locator('select').nth(2);
    await countrySelect.selectOption(education.country);

    // 学校名称
    const schoolInput = this.page.locator('input[placeholder*="学校"]');
    await schoolInput.fill(education.schoolName);

    // 专业
    const majorInput = this.page.locator('input[placeholder*="专业"]');
    await majorInput.fill(education.majorName);

    // GPA（如果提供）
    if (education.gpa) {
      const gpaInput = this.page.locator('input[placeholder*="GPA"]');
      await gpaInput.fill(education.gpa);
    }

    // 起始日期
    const dateInputs = this.page.locator('input[type="date"]');
    const dateCount = await dateInputs.count();
    await dateInputs.nth(dateCount - 2).fill(education.startDate);

    // 结束日期（如果提供）
    if (education.endDate) {
      await dateInputs.nth(dateCount - 1).fill(education.endDate);
    }

    // 是否有退学/开除经历
    if (education.hasWithdrawal !== undefined) {
      const withdrawalLabel = this.page.locator(
        `label:has-text("${education.hasWithdrawal ? '是' : '否'}")`
      );
      await withdrawalLabel.click();
    }

    console.log(`教育经历添加完成: ${education.schoolName}`);
  }

  /**
   * 填写签证历史
   */
  async fillVisaHistory(visa: VisaHistory): Promise<void> {
    console.log('开始填写签证历史...');

    const visaLabels = this.page.locator('label:has-text("是"), label:has-text("否")');

    // 是否持有或曾拥有该国签证
    const visaLabel = this.page.locator(
      `label:has-text("${visa.hasCurrentVisa ? '是' : '否'}")`
    ).nth(0);
    await visaLabel.click();

    // 是否有拒签史
    const rejectionLabel = this.page.locator(
      `label:has-text("${visa.hasRejection ? '是' : '否'}")`
    ).nth(1);
    await rejectionLabel.click();

    // 是否有驱逐记录
    const deportationLabel = this.page.locator(
      `label:has-text("${visa.hasDeportation ? '是' : '否'}")`
    ).nth(2);
    await deportationLabel.click();

    console.log('签证历史填写完成');
  }

  /**
   * 添加语言考试成绩
   */
  async addLanguageScore(score: LanguageScore): Promise<void> {
    console.log(`添加语言成绩: ${score.testName}`);

    // 点击添加按钮
    const addButtons = this.page.locator('button:has-text("添加")');
    await addButtons.nth(0).click();
    await this.page.waitForTimeout(300);

    // 考试名称
    const testSelect = this.page.locator('select[name*="testName"]');
    await testSelect.selectOption(score.testName);

    // 成绩
    const scoreInput = this.page.locator('input[placeholder*="成绩"]');
    await scoreInput.fill(score.score);

    // 考试日期
    const dateInputs = this.page.locator('input[type="date"]');
    await dateInputs.fill(score.testDate);

    // 有效期（如果提供）
    if (score.validityDate) {
      const validityInput = this.page.locator('input[placeholder*="有效期"]');
      await validityInput.fill(score.validityDate);
    }

    console.log(`语言成绩添加完成: ${score.testName}`);
  }

  /**
   * 添加工作或实习经历
   */
  async addWorkExperience(work: WorkExperience): Promise<void> {
    console.log(`添加工作经历: ${work.position} at ${work.company}`);

    // 点击添加按钮
    const addButtons = this.page.locator('button:has-text("添加")');
    await addButtons.nth(1).click();
    await this.page.waitForTimeout(300);

    // 公司名称
    const companyInput = this.page.locator('input[placeholder*="公司"]');
    await companyInput.fill(work.company);

    // 职位
    const positionInput = this.page.locator('input[placeholder*="职位"]');
    await positionInput.fill(work.position);

    // 起始日期
    const dateInputs = this.page.locator('input[type="date"]');
    await dateInputs.fill(work.startDate);

    // 结束日期
    await dateInputs.nth(1).fill(work.endDate);

    // 工作描述（如果提供）
    if (work.description) {
      const descriptionInput = this.page.locator('textarea[placeholder*="描述"]');
      await descriptionInput.fill(work.description);
    }

    console.log(`工作经历添加完成: ${work.position}`);
  }

  /**
   * 填写备注
   */
  async fillRemarks(remarks: string): Promise<void> {
    console.log('填写备注...');
    const remarksInput = this.page.locator('textarea[placeholder*="备注"]');
    await remarksInput.fill(remarks);
    console.log('备注填写完成');
  }

  /**
   * 上传文件
   */
  async uploadFiles(files: ApplicationFiles): Promise<void> {
    console.log('开始上传文件...');

    if (files.authenticationStatement) {
      const authButton = this.page.locator('button:has-text("点击上传")').nth(0);
      const input = authButton.locator('input[type="file"]');
      await input.setInputFiles(files.authenticationStatement);
    }

    if (files.diploma) {
      const diplomaButton = this.page.locator('button:has-text("点击上传")').nth(1);
      const input = diplomaButton.locator('input[type="file"]');
      await input.setInputFiles(files.diploma);
    }

    if (files.transcript) {
      const transcriptButton = this.page.locator('button:has-text("点击上传")').nth(2);
      const input = transcriptButton.locator('input[type="file"]');
      await input.setInputFiles(files.transcript);
    }

    console.log('文件上传完成');
  }

  /**
   * 验证表单数据
   */
  async validateFormData(data: ApplicationMaterialsData): Promise<void> {
    console.log('验证表单数据...');

    // 验证邮箱
    const emailInput = this.page.locator('input[type="email"]');
    await expect(emailInput).toHaveValue(data.personalInfo.email);

    // 验证手机号
    const phoneInput = this.page.locator('input[type="tel"]');
    await expect(phoneInput).toHaveValue(data.personalInfo.phoneNumber);

    console.log('表单数据验证完成');
  }

  /**
   * 提交表单
   */
  async submitForm(): Promise<void> {
    console.log('提交表单...');

    // 滚动到底部
    await this.page.evaluate(() => {
      window.scrollTo(0, document.body.scrollHeight);
    });

    // 等待按钮可见
    await this.page.waitForTimeout(500);

    // 点击提交按钮
    const submitButton = this.page.locator('button:has-text("确定提交")');
    await submitButton.click();

    // 等待确认对话框
    await this.page.waitForTimeout(500);

    // 点击确认
    const confirmButton = this.page.locator('button:has-text("确认")').last();
    await confirmButton.click();

    // 等待提交完成
    await this.page.waitForURL('**/master/addinfo**', { timeout: 10000 });

    console.log('表单提交完成');
  }

  /**
   * 获取当前页面的学生ID
   */
  async getStudentId(): Promise<string> {
    const url = this.page.url();
    const match = url.match(/id=([^&]+)/);
    return match ? match[1] : '';
  }

  /**
   * 检查表单是否已加载
   */
  async isFormLoaded(): Promise<boolean> {
    try {
      const form = this.page.locator('form').first();
      return await form.isVisible({ timeout: 5000 });
    } catch {
      return false;
    }
  }

  /**
   * 获取表单错误信息
   */
  async getFormErrors(): Promise<string[]> {
    const errorElements = this.page.locator('.el-form-item__error');
    const count = await errorElements.count();
    const errors: string[] = [];

    for (let i = 0; i < count; i++) {
      const text = await errorElements.nth(i).textContent();
      if (text) {
        errors.push(text.trim());
      }
    }

    return errors;
  }

  /**
   * 重置表单
   */
  async resetForm(): Promise<void> {
    console.log('重置表单...');
    const resetButton = this.page.locator('button:has-text("重置")');
    if (await resetButton.isVisible()) {
      await resetButton.click();
      await this.page.waitForTimeout(500);
    }
    console.log('表单已重置');
  }
}

export default ApplicationMaterialsFormHelper;
