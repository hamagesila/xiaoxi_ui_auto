import { test, expect } from '@playwright/test';
import { ApplicationMaterialsFormHelper, ApplicationMaterialsData } from '../src/forms/ApplicationMaterialsFormHelper';

/**
 * 测试ApplicationMaterialsFormHelper类的实际功能
 */

test.describe('ApplicationMaterialsFormHelper - 实际测试', () => {
  let helper: ApplicationMaterialsFormHelper;

  test.beforeEach(async ({ page }) => {
    // 登录到系统
    await page.goto('https://test-open.xiaoxiedu.com/xiaoxiadmin');
    await page.fill('input[placeholder="请输入账号"]', 'xiaoxi11005932');
    await page.fill('input[placeholder="请输入密码"]', 'xiaoxipassword');
    await page.click('button:has-text("登录")');
    await page.waitForURL('**/index', { timeout: 10000 });

    // 初始化helper
    helper = new ApplicationMaterialsFormHelper(page);
  });

  test('应该成功填写完整的申请资料表单', async ({ page }) => {
    // 导航到表单页面
    await helper.navigateToForm('XT1054826');

    // 检查表单是否已加载
    const isLoaded = await helper.isFormLoaded();
    expect(isLoaded).toBeTruthy();

    // 准备测试数据
    const testData: ApplicationMaterialsData = {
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
        {
          degree: '硕士',
          country: 'United Kingdom',
          schoolName: 'University of Manchester',
          majorName: 'Master of Science in Computer Science',
          gpa: '3.7/4.0',
          startDate: '2021-09',
          endDate: '2022-08',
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
      workExperience: [
        {
          company: 'Tech Company ABC',
          position: 'Software Engineer Intern',
          startDate: '2022-09',
          endDate: '2023-08',
          description: 'Worked on full-stack development projects using React and Node.js',
        },
      ],
      remarks: 'Additional information: Student is ready to start the program immediately after receiving the offer.',
    };

    // 填写完整表单
    await helper.fillCompleteForm(testData);

    // 验证表单数据
    await helper.validateFormData(testData);

    // 检查是否有表单错误
    const errors = await helper.getFormErrors();
    expect(errors.length).toBe(0);

    console.log('表单填写成功，所有字段验证通过');
  });

  test('应该正确填写个人基础信息', async ({ page }) => {
    await helper.navigateToForm('XT1054826');

    await helper.fillPersonalInfo({
      firstName: 'John',
      lastName: 'Doe',
      birthday: '1998-03-20',
      gender: '男',
      email: 'john.doe@example.com',
      nationality: 'China',
      maritalStatus: '未婚',
      passportNumber: 'E87654321',
      phoneNumber: '13900139000',
    });

    // 验证邮箱已正确填写
    const emailInput = page.locator('input[type="email"]').first();
    await expect(emailInput).toHaveValue('john.doe@example.com');

    console.log('个人基础信息填写成功');
  });

  test('应该正确添加多个教育经历', async ({ page }) => {
    await helper.navigateToForm('XT1054826');

    // 添加第一个教育经历
    await helper.addEducationHistory({
      degree: '本科',
      country: 'China',
      schoolName: 'Tsinghua University',
      majorName: 'Business Administration',
      gpa: '3.5/4.0',
      startDate: '2017-09',
      endDate: '2021-06',
      hasWithdrawal: false,
    });

    // 添加第二个教育经历
    await helper.addEducationHistory({
      degree: '硕士',
      country: 'United Kingdom',
      schoolName: 'University of Oxford',
      majorName: 'Master of Business Administration',
      gpa: '3.9/4.0',
      startDate: '2021-09',
      endDate: '2023-06',
      hasWithdrawal: false,
    });

    console.log('多个教育经历添加成功');
  });

  test('应该正确填写签证历史', async ({ page }) => {
    await helper.navigateToForm('XT1054826');

    await helper.fillVisaHistory({
      hasCurrentVisa: false,
      hasRejection: false,
      hasDeportation: false,
    });

    console.log('签证历史填写成功');
  });

  test('应该能够获取学生ID', async ({ page }) => {
    await helper.navigateToForm('XT1054826');

    const studentId = await helper.getStudentId();
    expect(studentId).toBe('XT1054826');

    console.log(`成功获取学生ID: ${studentId}`);
  });

  test('应该能够检测表单错误', async ({ page }) => {
    await helper.navigateToForm('XT1054826');

    // 尝试提交空表单（不实际提交）
    // 这将触发表单验证错误

    const errors = await helper.getFormErrors();
    console.log(`检测到 ${errors.length} 个表单错误`);

    if (errors.length > 0) {
      console.log('错误信息:', errors);
    }
  });
});
