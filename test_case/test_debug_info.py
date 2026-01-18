"""
调试信息保存示例

演示如何使用 ApplicationMaterialsFormHelper.save_debug_info()
来保存网页完整信息（HTML、元素、控制台日志、截图）用于调试
"""

import logging
from common.ApplicationMaterialsFormHelper import ApplicationMaterialsFormHelper

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def test_save_debug_info(browser_page):
    """
    示例：保存表单页面的完整调试信息

    这个测试演示如何在表单填写开始时保存完整的调试信息，
    包括HTML内容、所有交互控件信息、浏览器日志和截图。

    生成的文件：
    - form_debug_page.html - 完整HTML内容
    - form_debug_elements.json - 所有交互控件信息
    - form_debug_console.json - 浏览器控制台日志
    - form_debug_screenshot.png - 页面截图
    """
    logger.info("=" * 60)
    logger.info("演示：保存表单调试信息")
    logger.info("=" * 60)

    # 初始化助手类
    form_helper = ApplicationMaterialsFormHelper(browser_page)

    # 导航到表单页面
    form_helper.navigate_to_form('XT1054826')

    # 检查表单是否加载
    if not form_helper.is_form_loaded():
        logger.error("表单未能正确加载")
        return

    # 保存表单页面的完整调试信息
    logger.info("\n开始保存调试信息...")
    form_helper.save_debug_info("form_debug")

    logger.info("\n调试信息已保存到以下文件：")
    logger.info("✓ form_debug_page.html - 完整HTML内容")
    logger.info("✓ form_debug_elements.json - 交互控件信息")
    logger.info("✓ form_debug_console.json - 浏览器控制台日志")
    logger.info("✓ form_debug_screenshot.png - 页面截图")

    logger.info("\n这些信息可用于：")
    logger.info("1. 分析页面结构和元素定位")
    logger.info("2. 调试选择器问题")
    logger.info("3. 检查浏览器控制台错误")
    logger.info("4. 保存特定时刻的页面状态")


def test_debug_on_error(browser_page):
    """
    示例：在出现错误时保存调试信息

    这个模式对于排查问题非常有用：
    当填写表单出错时，自动保存该时刻的完整页面信息
    """
    logger.info("=" * 60)
    logger.info("演示：错误时保存调试信息")
    logger.info("=" * 60)

    form_helper = ApplicationMaterialsFormHelper(browser_page)
    form_helper.navigate_to_form('XT1054826')

    try:
        # 准备测试数据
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

        # 尝试填写表单
        form_helper.fill_complete_form(form_data)
        logger.info("✓ 表单填写成功")

    except Exception as e:
        # 如果出现错误，保存调试信息以便排查
        logger.error(f"表单填写失败: {e}")
        logger.info("正在保存错误时的调试信息...")
        form_helper.save_debug_info("error_debug")
        logger.info("✓ 调试信息已保存到 error_debug_* 文件")
        raise


if __name__ == "__main__":
    print("""
    ========================================
    调试信息保存示例
    ========================================

    这个文件中包含了如何使用 save_debug_info() 方法的示例：

    1. test_save_debug_info() - 主动保存调试信息
    2. test_debug_on_error() - 在出现错误时保存调试信息

    使用 pytest 运行这些测试：

    pytest test_case/test_debug_info.py::test_save_debug_info -v -s
    pytest test_case/test_debug_info.py::test_debug_on_error -v -s
    """)
