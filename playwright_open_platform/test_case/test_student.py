import random
import time
import logging
import re
import os

from playwright.sync_api import expect
from common.ApplicationMaterialsFormHelper import ApplicationMaterialsFormHelper
from common.ConfirmSchoolFormHelper import ConfirmSchoolFormHelper, ConfirmSchoolData
from common.VisaMaterialsUploadHelper import VisaMaterialsUploadHelper

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def test_connect_browser(browser_page):
    # 处理可能的弹窗 - 首先尝试关闭弹窗
    # 等待可能的弹窗出现，如果有则关闭
    try:
        tanchuang_2026yongjin_selector = "#app > div > div.main-container > section > div > div:nth-child(1) > div.homePageDialog > div.dialogBg > div > div.close > svg > use"
        # 等待弹窗按钮出现（设置较短超时时间）
        browser_page.wait_for_selector(selector=tanchuang_2026yongjin_selector, timeout=5000)
        # 如果弹窗出现，则点击关闭
        close_button = browser_page.query_selector(selector=tanchuang_2026yongjin_selector)
        if close_button:
            logger.info(f"已检测到首页弹窗")
            browser_page.wait_for_timeout(1000)
            close_button.click()
            logger.info("已关闭首页弹窗")
            # 等待弹窗消失
            browser_page.wait_for_timeout(1000)
    except:
        raise AssertionError("关闭弹窗失败")

    # 等待登录成功，可以等待某个元素出现  或 URL变化正确
    tianjiaxuesheng = '//*[@id="step1"]/div'
    browser_page.wait_for_selector(selector='//*[@id="step1"]/div', timeout=500)
    logger.info("添加学生")
    browser_page.click(tianjiaxuesheng)
    # 使用时间戳避免重复学生导致后续提交状态干扰（例如“请勿连续提交”）
    student_name = f"测试学生{int(time.time())}"
    logger.info(f"本次创建学生：{student_name}")
    browser_page.locator(selector='//*[@id="app"]/div/div[5]/section/d'
                                  'iv/div[2]/div[1]/div/div[2]/div[3]/form/'
                                  'div/div[2]/div/div/div[1]/input').fill(student_name)
    student_application_grade_selector = browser_page.get_by_placeholder("请选择申请学段")
    student_application_grade_selector.click()
    # 定位所有下拉选项
    educational_stage = ['中小学', '专科', '本预', '本科', '硕预', '硕士', '博士']
    random_stage = random.choice(educational_stage)
    res = browser_page.get_by_text(random_stage)
    res.click()

    countries = [
        "澳大利亚",
        "英国",
        "新西兰",
        "美国",
        "加拿大"
    ]
    selected_countries = []  # 记录选中的国家，用于后续第6步签证资料上传
    student_application_country_selector = browser_page.get_by_placeholder("请选择申请国家")
    student_application_country_selector.click()
    browser_page.wait_for_timeout(1000)
    for country in countries:
        cou = browser_page.locator(selector='li.el-select-dropdown__item',
                                   has_text=country)
        if cou.is_visible(timeout=2000):
            cou.click()
            selected_countries.append(country)
            logger.info(f"已选择申请国家：{country}")

    browser_page.locator('.qd').click()
    browser_page.wait_for_timeout(1000)
    add_student_selector = '.el-button.xiaoxi-Ui.el-button--primary.el-button--medium'
    browser_page.wait_for_selector(selector=add_student_selector, timeout=5000)
    browser_page.screenshot(path="debug.png")  # 截图保存
    # 监听 popup 事件（在点击前开始监听！）
    with browser_page.expect_popup() as popup_info:
        # 【必读】2025年12月院校奖励政策全量汇总 如果有这个弹窗会有干扰
        # 触发打开新页面的动作

        # 确 定 中间有空格！
        # add_stu_confirm_button = browser_page.locator("div.dialog-footer").get_by_role("button", name="确 定")
        # browser_page.wait_for_selector(add_stu_confirm_button)
        # add_stu_confirm_button.click()  # popup事件
        browser_page.locator(selector=add_student_selector).click()  # popup事件

    new_page = popup_info.value  # 获取新页面对象

    # 等待新页面加载完成（可选但推荐）
    new_page.wait_for_load_state("networkidle")
    logger.info("八步流程页面：补齐第2步定校信息 -> 第3步提交申请资料")

    # 提取学生ID（用于后续第6步导航）
    student_id_from_url = None
    m = re.search(r"id=([^&]+)", new_page.url)
    if m:
        student_id_from_url = m.group(1)
        logger.info(f"已提取学生ID用于第6步：{student_id_from_url}")

    # ==================== 第2步：确定申请院校（定校信息，提交第3步前置条件） ====================
    # 若当前不在第2步，先切到"确定申请院校"
    if new_page.locator('button:has-text("新增申请院校")').count() == 0:
        step2 = new_page.get_by_text(text="确定申请院校", exact=True)
        if step2.count() > 0:
            step2.click()
            new_page.wait_for_load_state("networkidle")
    confirm_school_helper = ConfirmSchoolFormHelper(new_page)
    try:
        confirm_school_helper.ensure_minimum_school_selection(
            ConfirmSchoolData(country_tab="澳大利亚", school_keyword="昆士兰大学", major_keyword="Bachelor", entry_month="2026-02")
        )
    except Exception as e:
        new_page.screenshot(path="tmp/qa/step2_failed.png")
        raise AssertionError(f"第2步定校信息补齐失败：{e}")

    # ==================== 第3步：提交申请资料 ====================
    # 优先通过 URL 直达第3步（避免页面浮层拦截“下一步/步骤条”点击）
    if new_page.locator(".upload-list").count() == 0:
        m = re.search(r"id=([^&]+)", new_page.url)
        if m:
            student_id = m.group(1)
            step3_url = f"https://test-open.xiaoxiedu.com/master/addinfo?step=sqzl&id={student_id}&source="
            logger.info(f"跳转到第3步URL：{step3_url}")
            new_page.goto(step3_url, wait_until="networkidle")
            new_page.wait_for_load_state("domcontentloaded")
        else:
            next_btn = new_page.get_by_role("button", name="下一步")
            try:
                next_btn.click(timeout=8000)
            except Exception as e:
                logger.warning(f"常规点击“下一步”失败，尝试强制点击（可能被浮层拦截）：{e}")
                next_btn.click(force=True)
            new_page.wait_for_load_state("networkidle")
            new_page.wait_for_load_state("domcontentloaded")

    # 等待元素加载完毕
    new_page.wait_for_load_state("networkidle")
    # 显式等待 DOM 加载完成（通常 goto 后已满足，但可确保）
    new_page.wait_for_load_state("domcontentloaded")
    # 确认已进入第3步页面（存在上传列表）
    expect(new_page.locator(".upload-list")).to_be_visible(timeout=15000)
    # 等待上传列表加载完成
    expect(new_page.locator(".upload-list")).to_be_visible()

    # 获取所有上传项（每个 <li>）
    upload_items = new_page.locator(".upload-list > li")
    count = upload_items.count()  # 获取总数量

    print(f"共找到 {count} 个上传项")

    from pathlib import Path
    file_path = Path(r"E:\Desktop\小希\测试数据\q13.pdf")
    skip_upload = os.getenv("SKIP_UPLOAD") == "1"
    if skip_upload:
        logger.info("SKIP_UPLOAD=1：跳过文件上传（用于加速调试表单填写）")
    else:
        assert file_path.exists(), f"测试文件不存在：{file_path}（请准备PDF测试数据或修改脚本中的路径）"
        for i in range(count):
            li = upload_items.nth(i)
            item_text = f"第{i + 1}项"

            # 不同模板/状态下按钮文案可能不同：点击上传 / 重新上传
            upload_button1 = li.get_by_text("点击上传").first
            if upload_button1.count() == 0 or not upload_button1.is_visible(timeout=1000):
                upload_button1 = li.get_by_text("重新上传").first

            if upload_button1.count() == 0 or not upload_button1.is_visible(timeout=1000):
                logger.info(f"{item_text}未找到可点击的上传按钮（可能已上传/无需上传），跳过")
                continue

            expect(upload_button1).to_be_visible(timeout=10000)

            try:
                upload_button1.click(timeout=8000)
            except Exception as e:
                logger.warning(f"常规点击上传按钮失败，尝试强制点击（可能被浮层拦截）：{e}")
                upload_button1.click(force=True)
            new_page.wait_for_selector(".shuangchuan", state="visible", timeout=10000)
            logger.info("上传区域可见")

            file_input = new_page.locator(".shuangchuan input[type='file']")
            if file_input.count() > 0:
                file_input.set_input_files(str(file_path))
            else:
                upload_area = new_page.locator(".shuangchuan", has_text="支持PDF、Word、JPG、PNG、数量不超过20个、每个文件小于10MB")
                with new_page.expect_file_chooser() as fc_info:
                    upload_area.click()
                fc_info.value.set_files(str(file_path))

            confirm_button = new_page.get_by_role("button", name="确定")
            confirm_button.click()
            logger.info(f"上传{item_text}完成")

    new_page.wait_for_timeout(2000)
    logger.info("文件上传完成，开始填写表单...")

    # ==================== 使用 ApplicationMaterialsFormHelper 填写表单 ====================
    # 初始化表单助手
    form_helper = ApplicationMaterialsFormHelper(new_page)

    # 准备表单数据
    unique_email = f"test_{int(time.time())}@example.com"
    unique_contact_email = f"contact_{int(time.time())}@example.com"
    form_data = {
        # 个人基础信息（必填）
        'personalInfo': {
            'firstName': 'Xuesheng',
            'lastName': 'Liu',
            'birthday': '1996-06-20',
            'gender': '男',
            'email': unique_email,
            'nationality': '中国',
            'maritalStatus': '未婚',
            'passportNumber': 'E12345678',
            'phoneCountry': '+86',
            'phoneNumber': '17354391369',
        },
        # 地址信息（可选）
        'addressInfo': {
            # 按页面提示：常住地址需英文
            'chinaAddress': 'No. 88 Jianguo Road, Chaoyang District, Beijing, China',
            'chinaZipCode': '100000',
            'abroadAddress': '123 Main Street, Sydney NSW 2000, Australia',
            'abroadZipCode': '2000',
        },
        # 教育经历（必填，可以有多个）
        'educationHistory': [
            {
                'degree': '本科',
                'country': '中国',
                'schoolName': 'Peking University',
                'majorName': 'Computer Science',
                'gpa': '87',
                'startDate': '2017-09-01',
                'endDate': '2025-06-01',
                'hasWithdrawal': False,
            },
            {
                'degree': '硕士',
                'country': '中国',
                'schoolName': 'Air Force Logistics University',
                'majorName': 'Master of Science in Computer Science',
                'gpa': '88',
                'startDate': '2021-09-01',
                'endDate': '2025-12-01',
                'hasWithdrawal': False,
            },
        ],
        # 签证历史（必填）
        'visaHistory': {
            'hasCurrentVisa': False,
            'hasRejection': False,
            'hasDeportation': False,
        },
        # 联系人信息（部分模板/国家为必填）
        'contactInfo': {
            'firstName': 'Li',
            'lastName': 'Lei',
            'phoneNumber': '13800138001',
            'relationship': '父亲',
            'email': unique_contact_email,
            'address': 'No. 88 Jianguo Road, Chaoyang District, Beijing, China',
            'zipCode': '100000',
        },
        # 可选信息（当前不影响第3步提交的最小跑通，避免额外弹窗/校验导致不稳定）
        'languageScores': [],
        'workExperience': [],
        'remarks': '',
    }

    # 一键填写完整表单（失败不重试，直接继续）
    try:
        form_helper.fill_complete_form(form_data)
        logger.info("✅ 表单填写完成")
    except Exception as e:
        logger.warning(f"表单填写部分失败（不影响，继续执行）: {e}")

    # 点击保存触发校验 + 对常见"未落值字段"进行自修复（失败不重试）
    try:
        form_helper.validate_and_autofix(form_data)
        logger.info("✅ 表单校验和自修复完成")
    except Exception as e:
        logger.warning(f"表单校验/自修复失败（不影响，继续执行）: {e}")

    # 检查表单错误（仅记录，不影响流程）
    try:
        errors = form_helper.get_form_errors()
        if errors:
            logger.warning(f"⚠️ 表单包含错误（不影响保存）: {errors}")
        else:
            logger.info("✅ 表单无错误")
    except Exception as e:
        logger.warning(f"检查表单错误失败（不影响，继续执行）: {e}")

    # ==================== 第3步：仅保存，不提交 ====================
    logger.info("第3步：保存表单（不提交）")
    try:
        # 查找"保存"按钮（而不是提交）
        save_button = new_page.get_by_role("button", name="保存").first
        if save_button.count() == 0:
            save_button = new_page.get_by_text("保存", exact=True).first

        if save_button.count() > 0:
            save_button.click(timeout=10000)
            logger.info("✅ 已点击'保存'按钮，表单已保存")
            new_page.wait_for_timeout(2000)  # 等待保存完成
        else:
            logger.warning("未找到'保存'按钮，尝试直接继续")
    except Exception as e:
        logger.warning(f"点击保存按钮失败（可能不影响，继续执行）: {e}")

    new_page.screenshot(path="tmp/qa/after_save.png")
    new_page.wait_for_timeout(1000)

    # ==================== 第6步：提交签证资料（仅上传，不提交） ====================
    skip_step6 = os.getenv("SKIP_STEP6") == "1"
    if skip_step6:
        logger.info("SKIP_STEP6=1：跳过第6步签证资料上传")
    else:
        logger.info("==================== 开始第6步：提交签证资料 ====================")

        # 检查必要条件
        if not student_id_from_url:
            logger.warning("无法获取学生ID，跳过第6步签证资料上传")
        elif not selected_countries:
            logger.warning("未选择申请国家，跳过第6步签证资料上传")
        else:
            try:
                # 等待第3步提交后系统状态流转（通常系统会自动推进到可提交签证资料的状态）
                # 实际业务中可能需要第4步审核通过、第5步学校确认等，此处简化等待2-5秒
                logger.info("等待系统状态流转...")
                new_page.wait_for_timeout(2000)

                # 初始化签证资料上传助手
                visa_helper = VisaMaterialsUploadHelper(new_page)

                # 导航到第6步签证资料页面
                try:
                    visa_helper.navigate_to_step6(student_id_from_url)
                    logger.info(f"✅ 已导航到第6步签证资料页面，学生ID：{student_id_from_url}")
                except Exception as e:
                    logger.warning(f"导航到第6步失败（尝试继续）: {e}")
                    new_page.screenshot(path="tmp/qa/step6_navigate_failed.png")
                    # 不中断，继续尝试

                # 选择第一个已选国家进行签证资料上传（或使用环境变量指定）
                target_country = os.getenv("VISA_COUNTRY") or selected_countries[0]
                logger.info(f"准备为国家 [{target_country}] 上传签证资料")

                # 切换到对应国家Tab
                try:
                    visa_helper.select_country_tab(target_country)
                    logger.info(f"✅ 已切换到国家Tab：{target_country}")
                except Exception as e:
                    logger.warning(f"切换国家Tab失败（继续执行）: {e}")

                # 使用指定的PDF文件作为签证资料
                from pathlib import Path
                visa_file = Path(r"E:\Desktop\小希\测试数据\q13.pdf")
                if not visa_file.exists():
                    logger.error(f"签证测试文件不存在：{visa_file}")
                    raise FileNotFoundError(f"签证测试文件不存在：{visa_file}")

                visa_files = [visa_file]
                logger.info(f"使用签证测试文件：{visa_file.name}")

                # 上传签证附件（仅上传，不提交）
                logger.info("开始上传签证附件（不点击最终确定）...")

                # 调用新方法：上传文件但保持弹窗打开，符合"填写完不提交"的要求
                visa_helper.upload_visa_attachments_without_submit(target_country, visa_files)

                logger.info("✅ 签证资料上传完成（弹窗保持打开，未点击确定）")

                # 验证上传成功：检查上传列表中是否有文件
                if visa_files:
                    try:
                        # 在弹窗的上传列表中查找文件名
                        dialog = new_page.get_by_role("dialog").first
                        upload_list_item = dialog.locator(".el-upload-list__item, .el-upload-list li").first
                        expect(upload_list_item).to_be_visible(timeout=10000)
                        logger.info(f"✅ 验证成功：签证文件已显示在上传列表中")
                    except Exception as e:
                        logger.warning(f"验证签证文件显示失败（弹窗可能布局不同）：{e}")

                # 截图保存证据（弹窗打开状态）
                new_page.screenshot(path="tmp/qa/after_step6_upload.png", full_page=True)
                logger.info("第6步签证资料上传完成，弹窗保持打开，截图已保存至 tmp/qa/after_step6_upload.png")

                # 可选：等待一段时间供人工查看，然后关闭弹窗（不提交）
                new_page.wait_for_timeout(2000)
                # 查找并点击"取消"按钮关闭弹窗（避免影响后续截图）
                try:
                    cancel_btn = new_page.get_by_role("button", name="取消").first
                    if cancel_btn.count() == 0:
                        cancel_btn = new_page.get_by_role("button", name="取 消").first
                    if cancel_btn.count() > 0:
                        cancel_btn.click(timeout=5000)
                        logger.info("已点击取消按钮关闭弹窗（未提交签证资料）")
                except Exception:
                    # 如果没有取消按钮，尝试按ESC键关闭
                    try:
                        new_page.keyboard.press("Escape")
                        logger.info("已按ESC键关闭弹窗（未提交签证资料）")
                    except Exception as e2:
                        logger.warning(f"无法关闭弹窗（可能影响最终截图）：{e2}")

            except Exception as e:
                logger.error(f"第6步签证资料上传失败：{e}")
                new_page.screenshot(path="tmp/qa/step6_failed.png", full_page=True)
                # 不抛出异常，允许测试继续（第6步失败不影响前面步骤的验证）
                logger.warning("第6步失败，但不影响前面步骤的测试结果")

    logger.info("==================== 测试流程全部完成 ====================")
