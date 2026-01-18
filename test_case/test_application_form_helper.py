"""
申请资料表单助手类使用示例

演示如何使用 ApplicationMaterialsFormHelper 填写表单的各种方式
"""

import logging
from playwright.sync_api import expect
from common.ApplicationMaterialsFormHelper import ApplicationMaterialsFormHelper

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def test_fill_form_complete_example(browser_page):
    """
    示例1：完整表单填写示例
    演示如何一键填写完整表单
    """
    logger.info("=" * 50)
    logger.info("示例1：完整表单填写")
    logger.info("=" * 50)

    # 初始化助手类
    form_helper = ApplicationMaterialsFormHelper(browser_page)

    # 导航到表单页面
    form_helper.navigate_to_form('XT1054826')

    # 检查表单是否已加载
    if not form_helper.is_form_loaded():
        logger.error("表单未能正确加载")
        return

    # 准备完整的表单数据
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
        'addressInfo': {
            'chinaAddress': '北京市朝阳区建国路88号',
            'chinaZipCode': '100000',
            'abroadAddress': '123 Main Street, Sydney NSW 2000, Australia',
            'abroadZipCode': '2000',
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
            {
                'degree': '硕士',
                'country': 'United Kingdom',
                'schoolName': 'University of Manchester',
                'majorName': 'Master of Science in Computer Science',
                'gpa': '3.7/4.0',
                'startDate': '2021-09',
                'endDate': '2022-08',
                'hasWithdrawal': False,
            },
        ],
        'visaHistory': {
            'hasCurrentVisa': False,
            'hasRejection': False,
            'hasDeportation': False,
        },
        'languageScores': [
            {
                'testName': '雅思',
                'score': '7.5',
                'testDate': '2023-06-15',
                'validityDate': '2025-06-15',
            },
        ],
        'workExperience': [
            {
                'company': 'Tech Company ABC',
                'position': 'Software Engineer Intern',
                'startDate': '2022-09',
                'endDate': '2023-08',
                'description': 'Worked on full-stack development projects using React and Node.js',
            },
        ],
        'remarks': 'Additional information: Student is ready to start the program immediately after receiving the offer.',
    }

    # 一键填写完整表单
    form_helper.fill_complete_form(form_data)

    # 验证表单数据
    form_helper.validate_form_data(form_data)

    # 检查表单错误
    errors = form_helper.get_form_errors()
    if errors:
        logger.error(f"表单包含错误: {errors}")
    else:
        logger.info("表单无错误")

    # 提交表单
    form_helper.submit_form()

    logger.info("✅ 完整表单填写成功！")


def test_fill_form_step_by_step(browser_page):
    """
    示例2：分步骤填写表单
    演示如何分步填写表单的各个部分，提供更细粒度的控制
    """
    logger.info("=" * 50)
    logger.info("示例2：分步骤填写表单")
    logger.info("=" * 50)

    form_helper = ApplicationMaterialsFormHelper(browser_page)
    form_helper.navigate_to_form('XT1054826')

    # 步骤1：填写个人信息
    logger.info("步骤1: 填写个人信息")
    form_helper.fill_personal_info({
        'firstName': 'John',
        'lastName': 'Doe',
        'birthday': '1998-03-20',
        'gender': '男',
        'email': 'john.doe@example.com',
        'nationality': 'China',
        'maritalStatus': '未婚',
        'phoneNumber': '13900139000',
    })

    # 步骤2：填写地址信息
    logger.info("步骤2: 填写地址信息")
    form_helper.fill_address_info({
        'chinaAddress': '上海市浦东新区世纪大道100号',
        'chinaZipCode': '200120',
    })

    # 步骤3：添加教育经历
    logger.info("步骤3: 添加教育经历")
    form_helper.add_education_history({
        'degree': '本科',
        'country': 'China',
        'schoolName': 'Tsinghua University',
        'majorName': 'Business Administration',
        'gpa': '3.5/4.0',
        'startDate': '2017-09',
        'endDate': '2021-06',
        'hasWithdrawal': False,
    })

    # 步骤4：填写签证历史
    logger.info("步骤4: 填写签证历史")
    form_helper.fill_visa_history({
        'hasCurrentVisa': False,
        'hasRejection': False,
        'hasDeportation': False,
    })

    # 步骤5：添加语言成绩
    logger.info("步骤5: 添加语言成绩")
    form_helper.add_language_score({
        'testName': '托福',
        'score': '105',
        'testDate': '2023-05-10',
    })

    # 步骤6：提交表单
    logger.info("步骤6: 提交表单")
    form_helper.submit_form()

    logger.info("✅ 分步骤填写完成！")


def test_fill_form_minimal(browser_page):
    """
    示例3：最小化填写
    演示如何只填写必填字段
    """
    logger.info("=" * 50)
    logger.info("示例3：最小化表单填写（仅必填字段）")
    logger.info("=" * 50)

    form_helper = ApplicationMaterialsFormHelper(browser_page)
    form_helper.navigate_to_form('XT1054826')

    # 仅填写必填字段
    form_data = {
        'personalInfo': {
            'firstName': 'Alice',
            'lastName': 'Wang',
            'birthday': '1997-08-22',
            'gender': '女',
            'email': 'alice.wang@example.com',
            'phoneNumber': '13800000000',
        },
        'educationHistory': [
            {
                'degree': '本科',
                'country': 'China',
                'schoolName': 'Fudan University',
                'majorName': 'Economics',
                'startDate': '2015-09',
                'endDate': '2019-06',
            },
        ],
        'visaHistory': {
            'hasCurrentVisa': False,
            'hasRejection': False,
            'hasDeportation': False,
        },
    }

    form_helper.fill_complete_form(form_data)
    form_helper.submit_form()

    logger.info("✅ 最小化表单填写完成！")


def test_multiple_education_histories(browser_page):
    """
    示例4：添加多个教育经历
    演示如何为同一个学生添加多个教育经历
    """
    logger.info("=" * 50)
    logger.info("示例4：添加多个教育经历")
    logger.info("=" * 50)

    form_helper = ApplicationMaterialsFormHelper(browser_page)
    form_helper.navigate_to_form('XT1054826')

    # 先填写个人信息
    form_helper.fill_personal_info({
        'firstName': 'Bob',
        'lastName': 'Smith',
        'birthday': '1996-12-10',
        'gender': '男',
        'email': 'bob.smith@example.com',
        'phoneNumber': '13812345678',
    })

    # 添加多个教育经历
    educations = [
        {
            'degree': '高中',
            'country': 'China',
            'schoolName': 'Beijing High School',
            'majorName': 'General Education',
            'startDate': '2012-09',
            'endDate': '2015-06',
        },
        {
            'degree': '本科',
            'country': 'China',
            'schoolName': 'Zhejiang University',
            'majorName': 'Electrical Engineering',
            'gpa': '3.7/4.0',
            'startDate': '2015-09',
            'endDate': '2019-06',
        },
        {
            'degree': '硕士',
            'country': 'United States',
            'schoolName': 'Stanford University',
            'majorName': 'Computer Science',
            'gpa': '3.9/4.0',
            'startDate': '2019-09',
            'endDate': '2021-06',
        },
    ]

    for education in educations:
        form_helper.add_education_history(education)
        logger.info(f"已添加教育经历: {education['schoolName']}")

    # 填写签证历史
    form_helper.fill_visa_history({
        'hasCurrentVisa': False,
        'hasRejection': False,
        'hasDeportation': False,
    })

    form_helper.submit_form()

    logger.info("✅ 多个教育经历添加完成！")


def test_error_handling(browser_page):
    """
    示例5：错误处理
    演示如何处理表单错误
    """
    logger.info("=" * 50)
    logger.info("示例5：错误处理和验证")
    logger.info("=" * 50)

    form_helper = ApplicationMaterialsFormHelper(browser_page)
    form_helper.navigate_to_form('XT1054826')

    # 检查表单是否加载
    if not form_helper.is_form_loaded():
        logger.error("表单未能正确加载")
        return

    # 尝试填写表单
    try:
        form_data = {
            'personalInfo': {
                'firstName': 'Test',
                'lastName': 'User',
                'birthday': '2000-01-01',
                'gender': '男',
                'email': 'test@example.com',
                'phoneNumber': '13800138000',
            },
            'educationHistory': [
                {
                    'degree': '本科',
                    'country': 'China',
                    'schoolName': 'Test University',
                    'majorName': 'Test Major',
                    'startDate': '2018-09',
                    'endDate': '2022-06',
                },
            ],
            'visaHistory': {
                'hasCurrentVisa': False,
                'hasRejection': False,
                'hasDeportation': False,
            },
        }

        form_helper.fill_complete_form(form_data)

        # 验证表单
        form_helper.validate_form_data(form_data)

        # 检查错误
        errors = form_helper.get_form_errors()
        if errors:
            logger.error(f"表单验证失败，错误信息: {errors}")
            return

        # 提交表单
        form_helper.submit_form()
        logger.info("✅ 表单提交成功")

    except Exception as e:
        logger.error(f"表单处理失败: {e}")
        logger.info("已捕获异常，继续执行其他测试")
