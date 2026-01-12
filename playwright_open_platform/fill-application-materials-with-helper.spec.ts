import { test, expect, Page } from '@playwright/test';
import {
  ApplicationMaterialsFormHelper,
  ApplicationMaterialsData,
  PersonalInfo,
  EducationHistory,
  VisaHistory
} from './src/forms/ApplicationMaterialsFormHelper';

/**
 * 使用ApplicationMaterialsFormHelper填写申请资料表单的完整示例
 *
 * 此测试展示如何使用ApplicationMaterialsFormHelper类来自动化填写
 * 小希留学平台第三步"提交申请资料"的表单
 */

test.describe('使用ApplicationMaterialsFormHelper填写表单', () => {
  let helper: ApplicationMaterialsFormHelper;

  test.beforeEach(async ({ page }) => {
    // 初始化helper
    helper = new ApplicationMaterialsFormHelper(page);
  });

  test('示例1：填写完整的申请资料表单', async ({ page }) => {
    // 准备完整的测试数据
    const applicationData: ApplicationMaterialsData = {
      // 个人基础信息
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

      // 地址信息
      addressInfo: {
        chinaAddress: '北京市朝阳区建国路88号',
        chinaZipCode: '100000',
        abroadAddress: '123 Main Street, Sydney NSW 2000, Australia',
        abroadZipCode: '2000',
      },

      // 教育经历（可以有多个）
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

      // 签证历史
      visaHistory: {
        hasCurrentVisa: false,
        hasRejection: false,
        hasDeportation: false,
      },

      // 语言成绩（可选）
      languageScores: [
        {
          testName: '雅思',
          score: '7.5',
          testDate: '2023-06-15',
          validityDate: '2025-06-15',
        },
      ],

      // 工作经历（可选）
      workExperience: [
        {
          company: 'Tech Company ABC',
          position: 'Software Engineer Intern',
          startDate: '2022-09',
          endDate: '2023-08',
          description: 'Worked on full-stack development projects using React and Node.js',
        },
      ],

      // 备注（可选）
      remarks: 'Additional information: Student is ready to start the program immediately after receiving the offer.',
    };

    // 导航到表单页面（替换为实际的学生ID）
    await helper.navigateToForm('XT1054826');

    // 一键填写完整表单
    await helper.fillCompleteForm(applicationData);

    // 验证表单数据
    await helper.validateFormData(applicationData);

    // 提交表单
    await helper.submitForm();

    console.log('✅ 完整表单填写并提交成功！');
  });

  test('示例2：只填写必填字段', async ({ page }) => {
    // 准备只包含必填字段的数据
    const minimalData: ApplicationMaterialsData = {
      personalInfo: {
        firstName: 'John',
        lastName: 'Doe',
        birthday: '1998-03-20',
        gender: '男',
        email: 'john.doe@example.com',
        phoneNumber: '13900139000',
      },
      educationHistory: [
        {
          degree: '本科',
          country: 'China',
          schoolName: 'Tsinghua University',
          majorName: 'Business Administration',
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

    await helper.navigateToForm('XT1054826');
    await helper.fillCompleteForm(minimalData);

    console.log('✅ 必填字段填写完成！');
  });

  test('示例3：分步填写表单', async ({ page }) => {
    // 如果需要更精细的控制，可以分步填写
    await helper.navigateToForm('XT1054826');

    // 步骤1：填写个人信息
    await helper.fillPersonalInfo({
      firstName: 'Alice',
      lastName: 'Wang',
      birthday: '1997-08-22',
      gender: '女',
      email: 'alice.wang@example.com',
      nationality: 'China',
      maritalStatus: '未婚',
      phoneNumber: '13800000000',
    });

    // 步骤2：填写地址信息
    await helper.fillAddressInfo({
      chinaAddress: '上海市浦东新区世纪大道100号',
      chinaZipCode: '200120',
    });

    // 步骤3：添加教育经历
    await helper.addEducationHistory({
      degree: '硕士',
      country: 'United States',
      schoolName: 'Stanford University',
      majorName: 'Data Science',
      gpa: '3.9/4.0',
      startDate: '2021-09',
      endDate: '2023-06',
      hasWithdrawal: false,
    });

    // 步骤4：填写签证历史
    await helper.fillVisaHistory({
      hasCurrentVisa: false,
      hasRejection: false,
      hasDeportation: false,
    });

    // 步骤5：添加语言成绩
    await helper.addLanguageScore({
      testName: '托福',
      score: '105',
      testDate: '2023-05-10',
    });

    // 步骤6：填写备注
    await helper.fillRemarks('申请人对人工智能和机器学习领域有浓厚兴趣');

    console.log('✅ 分步填写完成！');
  });

  test('示例4：添加多个教育经历', async ({ page }) => {
    await helper.navigateToForm('XT1054826');

    // 添加本科经历
    await helper.addEducationHistory({
      degree: '本科',
      country: 'China',
      schoolName: 'Fudan University',
      majorName: 'Economics',
      gpa: '3.6/4.0',
      startDate: '2015-09',
      endDate: '2019-06',
      hasWithdrawal: false,
    });

    // 添加硕士经历
    await helper.addEducationHistory({
      degree: '硕士',
      country: 'United Kingdom',
      schoolName: 'London School of Economics',
      majorName: 'Finance',
      gpa: '3.8/4.0',
      startDate: '2019-09',
      endDate: '2020-11',
      hasWithdrawal: false,
    });

    console.log('✅ 多个教育经历添加成功！');
  });

  test('示例5：处理表单错误', async ({ page }) => {
    await helper.navigateToForm('XT1054826');

    // 检查表单是否已加载
    const isLoaded = await helper.isFormLoaded();
    expect(isLoaded).toBeTruthy();

    // 获取学生ID
    const studentId = await helper.getStudentId();
    console.log(`当前学生ID: ${studentId}`);

    // 检查表单错误
    const errors = await helper.getFormErrors();
    console.log(`检测到 ${errors.length} 个表单错误`);

    if (errors.length > 0) {
      console.log('表单错误详情:', errors);
    }
  });

  test('示例6：完整流程 - 从导航到提交', async ({ page }) => {
    // 这是一个完整的端到端测试示例

    // 1. 导航到表单
    console.log('1. 导航到申请资料表单页面...');
    await helper.navigateToForm('XT1054826');

    // 2. 检查表单加载状态
    console.log('2. 检查表单是否已加载...');
    const isLoaded = await helper.isFormLoaded();
    if (!isLoaded) {
      throw new Error('表单未能正确加载');
    }

    // 3. 准备数据
    console.log('3. 准备申请资料数据...');
    const data: ApplicationMaterialsData = {
      personalInfo: {
        firstName: 'Li',
        lastName: 'Ming',
        birthday: '1996-12-10',
        gender: '男',
        email: 'liming@example.com',
        nationality: 'China',
        maritalStatus: '未婚',
        passportNumber: 'E98765432',
        phoneCountry: '+86',
        phoneNumber: '13812345678',
      },
      educationHistory: [
        {
          degree: '本科',
          country: 'China',
          schoolName: 'Zhejiang University',
          majorName: 'Electrical Engineering',
          gpa: '3.7/4.0',
          startDate: '2018-09',
          endDate: '2022-06',
          hasWithdrawal: false,
        },
      ],
      visaHistory: {
        hasCurrentVisa: false,
        hasRejection: false,
        hasDeportation: false,
      },
      remarks: '申请人希望攻读电气工程硕士学位',
    };

    // 4. 填写表单
    console.log('4. 开始填写表单...');
    await helper.fillCompleteForm(data);

    // 5. 验证数据
    console.log('5. 验证表单数据...');
    await helper.validateFormData(data);

    // 6. 检查错误
    console.log('6. 检查表单错误...');
    const errors = await helper.getFormErrors();
    expect(errors.length).toBe(0);

    // 7. 提交表单
    console.log('7. 提交表单...');
    await helper.submitForm();

    console.log('✅ 完整流程执行成功！');
  });
});

/**
 * 数据驱动测试：使用不同的测试数据集
 */
test.describe('数据驱动测试 - 使用Helper', () => {
  // 定义多组测试数据
  const testDatasets = [
    {
      name: '中国学生申请澳洲硕士',
      studentId: 'XT1054826',
      data: {
        personalInfo: {
          firstName: 'Zhang',
          lastName: 'San',
          birthday: '1995-01-15',
          gender: '男' as const,
          email: 'zhangsan@example.com',
          nationality: 'China',
          phoneNumber: '13800138000',
        },
        educationHistory: [
          {
            degree: '本科' as const,
            country: 'China',
            schoolName: 'Beijing Normal University',
            majorName: 'Education',
            gpa: '3.5/4.0',
            startDate: '2016-09',
            endDate: '2020-06',
          },
        ],
        visaHistory: {
          hasCurrentVisa: false,
          hasRejection: false,
          hasDeportation: false,
        },
      },
    },
    {
      name: '英国学生申请美国博士',
      studentId: 'XT1054826',
      data: {
        personalInfo: {
          firstName: 'James',
          lastName: 'Smith',
          birthday: '1992-06-22',
          gender: '男' as const,
          email: 'james.smith@example.com',
          nationality: 'Other',
          phoneNumber: '447911123456',
        },
        educationHistory: [
          {
            degree: '硕士' as const,
            country: 'United Kingdom',
            schoolName: 'University of Cambridge',
            majorName: 'Physics',
            gpa: '3.9/4.0',
            startDate: '2018-10',
            endDate: '2020-09',
          },
        ],
        visaHistory: {
          hasCurrentVisa: false,
          hasRejection: false,
          hasDeportation: false,
        },
      },
    },
  ];

  testDatasets.forEach((dataset) => {
    test(`数据集: ${dataset.name}`, async ({ page }) => {
      const helper = new ApplicationMaterialsFormHelper(page);

      await helper.navigateToForm(dataset.studentId);
      await helper.fillCompleteForm(dataset.data);

      const errors = await helper.getFormErrors();
      expect(errors.length).toBe(0);

      console.log(`✅ ${dataset.name} - 测试通过`);
    });
  });
});
