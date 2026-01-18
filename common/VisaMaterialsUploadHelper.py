"""
签证资料（第6步）上传助手

目标：根据入参（国家）上传对应的签证附件（用于“补交签证资料/提交签证资料”场景）。
"""

from __future__ import annotations

import logging
import random
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from playwright.sync_api import Page, expect

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class VisaMaterialsUploadHelper:
    def __init__(self, page: Page, base_url: str = "https://test-open.xiaoxiedu.com"):
        self.page = page
        self.base_url = base_url.rstrip("/")

    @staticmethod
    def _country_code(country: str) -> str:
        country = (country or "").strip()
        mapping = {
            "英国": "UK",
            "澳大利亚": "AU",
            "新西兰": "NZ",
            "美国": "US",
            "加拿大": "CA",
        }
        return mapping.get(country, country.replace(" ", "")[:16] or "UNKNOWN")

    @staticmethod
    def _ensure_dummy_pdf(path: Path, title: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            return
        content = f"%PDF-1.4\n% Dummy PDF for {title}\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"
        path.write_bytes(content.encode("utf-8", errors="ignore"))

    def build_country_files(self, country: str, pdf_dir: Optional[str] = None, max_files: int = 30) -> List[Path]:
        """
        从指定目录查找PDF文件用于上传，如果没有PDF文件则使用默认逻辑生成。

        Args:
            country: 国家名称
            pdf_dir: PDF文件目录路径，如果为None则使用默认逻辑
            max_files: 最大文件数量，默认30

        Returns:
            PDF文件路径列表
        """
        # 如果指定了PDF目录，尝试从该目录读取PDF文件
        if pdf_dir:
            pdf_dir_path = Path(pdf_dir)
            if pdf_dir_path.exists() and pdf_dir_path.is_dir():
                # 查找目录中所有PDF文件
                pdf_files = list(pdf_dir_path.glob("*.pdf"))
                if pdf_files:
                    # 随机打乱文件列表
                    random.shuffle(pdf_files)
                    # 返回指定数量的文件
                    selected_files = pdf_files[:max_files]
                    logger.info(f"✅ 从目录 {pdf_dir} 中找到 {len(pdf_files)} 个PDF文件，随机选择 {len(selected_files)} 个用于上传")
                    logger.info(f"选中的文件：{[f.name for f in selected_files[:5]]}{'...' if len(selected_files) > 5 else ''}")
                    return selected_files
                else:
                    logger.warning(f"⚠️ 目录 {pdf_dir} 中没有PDF文件，将使用默认生成逻辑")
            else:
                logger.warning(f"⚠️ 目录 {pdf_dir} 不存在或不是目录，将使用默认生成逻辑")

        # 默认逻辑：生成国家对应的测试附件文件
        logger.info(f"使用默认逻辑生成 {country} 的签证材料文件")
        code = self._country_code(country)
        out_dir = Path("tmp/qa/visa") / code
        plan: Dict[str, List[str]] = {
            "UK": ["passport", "cas", "tb_report", "bank_statement", "visa_info_form"],
            "AU": ["passport", "coe", "oshc", "gte_statement", "bank_statement"],
            "US": ["passport", "i20", "sevis_receipt", "ds160", "bank_statement"],
            "CA": ["passport", "loa", "gic", "medical", "bank_statement"],
            "NZ": ["passport", "offer_letter", "evisa", "medical", "bank_statement"],
        }
        doc_keys = plan.get(code, ["passport", "bank_statement", "supporting_doc"])
        files: List[Path] = []
        for key in doc_keys[:min(10, max_files)]:
            p = out_dir / f"{code.lower()}_{key}.pdf"
            self._ensure_dummy_pdf(p, f"{country}-{key}")
            files.append(p)
        logger.info(f"✅ 已生成 {len(files)} 个默认PDF文件")
        return files

    def navigate_to_step6(self, student_id: str) -> None:
        url = f"{self.base_url}/master/applyVisa?step=visa&id={student_id}&source="
        logger.info(f"导航到第6步签证资料页面: {url}")
        self.page.goto(url, wait_until="domcontentloaded")
        self.page.wait_for_load_state("networkidle")
        expect(self.page.get_by_text("签证材料").first).to_be_visible(timeout=15000)

    def select_country_tab(self, country: str) -> None:
        """
        选择国家Tab并点击确定按钮确认选择
        """
        country = (country or "").strip()
        if not country:
            return

        # 步骤1：查找并点击国家Tab
        tab = self.page.locator(".el-tabs__item:visible", has_text=country).first
        if tab.count() == 0:
            tab = self.page.locator("button:visible", has_text=country).first
        if tab.count() == 0:
            tab = self.page.get_by_text(country, exact=True).first
        if tab.count() == 0:
            logger.warning(f"未找到国家Tab：{country}（将继续执行）")
            return

        try:
            tab.click(timeout=5000)
            logger.info(f"✅ 已点击国家Tab：{country}")
        except Exception:
            tab.click(force=True)
            logger.info(f"✅ 已强制点击国家Tab：{country}")

        self.page.wait_for_timeout(500)

        # 步骤2：查找并点击"确定"按钮确认国家选择
        try:
            # 尝试多种选择器查找确定按钮
            confirm_btn = self.page.get_by_role("button", name="确定").first
            if confirm_btn.count() == 0:
                confirm_btn = self.page.get_by_role("button", name="确 定").first
            if confirm_btn.count() == 0:
                confirm_btn = self.page.get_by_text("确定", exact=True).first

            if confirm_btn.count() > 0 and confirm_btn.is_visible(timeout=2000):
                try:
                    confirm_btn.click(timeout=5000)
                except Exception:
                    # 如果常规点击失败（可能被dialog拦截），使用强制点击
                    confirm_btn.click(force=True)
                logger.info(f"✅ 已点击确定按钮，确认选择国家：{country}")
                self.page.wait_for_timeout(1000)  # 等待页面更新
            else:
                logger.warning("未找到确定按钮，可能已自动确认")
        except Exception as e:
            logger.warning(f"点击确定按钮失败（可能不需要）：{e}")

    def _open_upload_dialog(self):
        """
        兼容两种入口：补交签证资料 / 提交签证资料（若存在）。
        可能会遇到签证信息问卷，需要先填写问卷。
        """
        triggers = [
            self.page.get_by_text("补交签证资料", exact=True).first,
            self.page.get_by_text("提交签证资料", exact=True).first,
            self.page.get_by_role("button", name="补交签证资料").first,
            self.page.get_by_role("button", name="提交签证资料").first,
        ]
        btn = None
        for t in triggers:
            try:
                if t.count() > 0 and t.is_visible(timeout=1000):
                    btn = t
                    break
            except Exception:
                continue
        if btn is None:
            logger.error("未找到补交签证资料或提交签证资料入口按钮")
            self.page.screenshot(path="tmp/qa/no_upload_button.png")
            raise AssertionError("未找到补交签证资料或提交签证资料入口按钮")

        try:
            btn.click(timeout=5000)
            logger.info("✅ 已点击签证资料上传按钮")
        except Exception:
            btn.click(force=True)
            logger.info("✅ 已强制点击签证资料上传按钮")

        # 等待弹窗出现
        self.page.wait_for_timeout(1000)

        # 检查是否出现签证信息问卷（某些国家可能需要先填写问卷）
        try:
            questionnaire_dialog = self.page.locator('[role="dialog"]:visible', has_text="请选择申请人填报信息").first
            if questionnaire_dialog.count() == 0:
                questionnaire_dialog = self.page.locator('.el-dialog:visible', has_text="申请人").first

            if questionnaire_dialog.count() > 0 and questionnaire_dialog.is_visible(timeout=2000):
                logger.info("检测到签证信息问卷，开始填写...")
                # 找到所有单选按钮组，选择第一个选项
                radio_groups = questionnaire_dialog.locator('.el-radio-group')
                for i in range(radio_groups.count()):
                    try:
                        first_radio = radio_groups.nth(i).locator('.el-radio').first
                        if first_radio.count() > 0:
                            first_radio.click(timeout=2000)
                    except Exception:
                        pass
                logger.info("✅ 已填写签证信息问卷的所有单选项")

                # 等待一下看是否有上传区域出现
                self.page.wait_for_timeout(1000)

                # 检查问卷对话框中是否有文件上传区域
                upload_in_questionnaire = questionnaire_dialog.locator('input[type="file"]').first
                if upload_in_questionnaire.count() > 0:
                    logger.info("✅ 问卷对话框中包含文件上传区域，将在问卷中上传文件")
                    # 如果问卷中有上传区域，就返回这个对话框用于后续上传
                    # 不点击确定按钮，让调用者上传文件后再决定
                    return questionnaire_dialog

                # 如果没有上传区域，点击确定提交问卷，期待后续弹出上传对话框
                confirm_questionnaire = questionnaire_dialog.get_by_role("button", name="确定").first
                if confirm_questionnaire.count() == 0:
                    confirm_questionnaire = questionnaire_dialog.get_by_role("button", name="确 定").first
                if confirm_questionnaire.count() > 0:
                    try:
                        confirm_questionnaire.click(timeout=5000)
                    except Exception:
                        confirm_questionnaire.click(force=True)
                    logger.info("✅ 已提交签证信息问卷（问卷中无文件上传区域）")
                    self.page.wait_for_timeout(2000)  # 等待问卷提交后加载上传对话框
        except Exception as e:
            logger.warning(f"检查签证信息问卷时出错（可能不需要）：{e}")

        # 尝试多种选择器查找上传附件的弹窗
        # 注意：问卷提交后，需要重新查找上传对话框
        logger.info("正在查找签证附件上传对话框...")
        dialog = self.page.get_by_role("dialog", name="补交签证资料").first
        if dialog.count() == 0:
            dialog = self.page.get_by_role("dialog", name="提交签证资料").first
        if dialog.count() == 0:
            dialog = self.page.get_by_role("dialog", name="上传附件").first
        if dialog.count() == 0:
            # 如果找不到特定名称的dialog，找任何可见的dialog
            dialog = self.page.locator(".el-dialog:visible").first
        if dialog.count() == 0:
            dialog = self.page.locator('[role="dialog"]:visible').first

        try:
            expect(dialog).to_be_visible(timeout=10000)
            logger.info("✅ 签证资料上传弹窗已显示")
        except Exception as e:
            logger.error(f"签证资料上传弹窗未找到: {e}")
            self.page.screenshot(path="tmp/qa/no_dialog.png")
            raise

        return dialog

    def upload_visa_attachments_without_submit(self, country: str, file_paths: Sequence[Path]) -> None:
        """
        上传签证附件但不点击最终提交按钮

        工作流程：
        1. 点击"提交签证资料"按钮 → 打开签证信息问卷
        2. 填写问卷并提交 → 返回签证材料页面
        3. 在页面上上传文件（非弹窗模式）
        4. 不点击最终"提交"按钮
        """
        if not file_paths:
            raise ValueError("file_paths 为空，无法上传")

        files = [str(Path(p)) for p in file_paths]
        logger.info(f"准备上传签证附件（country={country}）：{[Path(p).name for p in file_paths]}")

        # 步骤1: 打开上传对话框（实际是打开问卷对话框）
        try:
            dialog = self._open_upload_dialog()
            # 如果 _open_upload_dialog 返回了问卷对话框（包含文件上传），则在对话框中上传
            if dialog and dialog.locator('input[type="file"]').count() > 0:
                logger.info("在签证信息问卷对话框中上传文件...")
                self._upload_files_in_dialog(dialog, files, country)
                return
        except Exception as e:
            # 如果没有对话框或对话框已关闭，说明需要在页面上上传
            logger.info(f"未找到签证上传对话框（可能已返回主页面）: {e}")

        # 步骤2: 在页面上上传文件（问卷提交后的主页面上传模式）
        logger.info("在签证材料页面上上传文件...")
        self._upload_files_on_page(files, country)

    def _upload_files_in_dialog(self, dialog, files: List[str], country: str) -> None:
        """
        在对话框中上传文件（如果问卷对话框包含文件上传区域）
        """
        upload_input = dialog.locator('input[type="file"]').first
        if upload_input.count() > 0:
            upload_input.set_input_files(files)
            logger.info("✅ 已通过文件input上传文件")
        else:
            # 尝试多种文本匹配查找上传区域
            upload_area = None
            upload_texts = ["点击上传", "上传附件", "选择文件", "点击选择文件", "上传"]
            for text in upload_texts:
                area = dialog.get_by_text(text).first
                if area.count() > 0:
                    try:
                        if area.is_visible(timeout=1000):
                            upload_area = area
                            logger.info(f"找到上传区域（文本：{text}）")
                            break
                    except Exception:
                        continue

            if upload_area is None:
                raise AssertionError("无法在问卷中找到上传区域")

            # 点击上传区域并设置文件
            with self.page.expect_file_chooser() as fc_info:
                try:
                    upload_area.click(timeout=5000)
                except Exception:
                    upload_area.click(force=True)
            fc_info.value.set_files(files)
            logger.info("✅ 已通过点击上传区域上传文件")

    def _get_upload_field_info(self) -> Dict[str, str]:
        """
        获取所有上传字段的信息（字段名、类型）
        返回格式：{field_name: requirement_level}
        requirement_level: "必传", "建议", "符必", "选填"
        """
        field_info = {}

        # 获取所有包含"必传"、"建议"、"符必"、"选填"的上传字段
        requirement_levels = ["必传", "建议", "符必", "选填"]

        for level in requirement_levels:
            elements = self.page.get_by_text(level, exact=True)
            for i in range(elements.count()):
                try:
                    element = elements.nth(i)
                    # 获取父级包含字段描述的容器
                    parent = element.locator("xpath=ancestor::*[.//button[contains(text(), '点击上传')]]").first
                    if parent.count() > 0:
                        # 查找字段描述文本
                        field_name_elem = parent.locator("p, span, div").filter(has_not=self.page.get_by_text(level))
                        if field_name_elem.count() > 0:
                            field_name = field_name_elem.first.text_content().strip()
                            if field_name:
                                field_info[field_name] = level
                except Exception:
                    pass

        return field_info

    def _upload_files_on_page(self, files: List[str], country: str) -> None:
        """
        在页面上上传文件（问卷提交后，直接在签证材料页面上上传）
        智能上传：优先上传到必传和建议字段
        """
        # 等待页面加载完成
        self.page.wait_for_timeout(1000)

        # 查找所有"点击上传"按钮
        upload_buttons = self.page.get_by_text("点击上传")
        if upload_buttons.count() == 0:
            logger.warning("未找到'点击上传'按钮，尝试查找其他上传按钮...")
            upload_buttons = self.page.locator('[type="button"]', has_text="上传")

        if upload_buttons.count() == 0:
            self.page.screenshot(path="tmp/qa/no_upload_buttons.png")
            logger.warning("未找到任何上传按钮，将直接查找file input")
            # 尝试找file input
            file_inputs = self.page.locator('input[type="file"]')
            if file_inputs.count() > 0:
                file_inputs.first.set_input_files(files)
                logger.info("✅ 已通过file input上传文件")
                return
            raise AssertionError("无法找到上传方式")

        # 获取字段信息
        field_info = self._get_upload_field_info()

        # 按优先级排序：必传 > 建议 > 符必 > 选填
        priority_order = {"必传": 0, "建议": 1, "符必": 2, "选填": 3}
        priority_buttons = []

        # 标记上传过的按钮索引
        uploaded_indices = set()

        # 上传到必传和建议字段（优先级最高）
        required_levels = ["必传", "建议"]

        button_count = upload_buttons.count()
        available_files = files[:button_count] if len(files) < button_count else files

        logger.info(f"找到 {button_count} 个上传按钮，将按优先级上传...")
        logger.info(f"可用的文件数：{len(available_files)}，文件：{[Path(p).name for p in available_files]}")

        # 先上传必传和建议字段
        for i in range(button_count):
            try:
                current_buttons = self.page.get_by_text("点击上传")
                if current_buttons.count() <= i:
                    continue

                button = current_buttons.nth(i)

                # 检查按钮是否可见
                if not button.is_visible(timeout=2000):
                    continue

                # 获取这个按钮对应的字段要求级别
                try:
                    parent = button.locator("xpath=ancestor::*[.//*[contains(text(), '必传') or contains(text(), '建议') or contains(text(), '符必') or contains(text(), '选填')]]").first
                    if parent.count() > 0:
                        req_elem = parent.locator("text=/必传|建议|符必|选填/").first
                        if req_elem.count() > 0:
                            req_level = req_elem.text_content().strip()

                            # 优先上传必传和建议字段
                            if req_level in required_levels and len(uploaded_indices) < len(available_files):
                                # 点击按钮并上传文件
                                file_to_upload = available_files[len(uploaded_indices)]
                                with self.page.expect_file_chooser() as fc_info:
                                    try:
                                        button.click(timeout=5000)
                                    except Exception:
                                        button.click(force=True)

                                fc_info.value.set_files([file_to_upload])
                                uploaded_indices.add(i)
                                logger.info(f"✅ 第 {i+1}/{button_count} 个字段（{req_level}）已上传：{Path(file_to_upload).name}")
                                self.page.wait_for_timeout(800)
                except Exception:
                    pass

            except Exception as e:
                logger.warning(f"上传第 {i+1} 个附件失败（继续下一个）：{e}")
                continue

        # 再上传符必和选填字段（如果还有文件）
        for i in range(button_count):
            if i in uploaded_indices:
                continue

            try:
                current_buttons = self.page.get_by_text("点击上传")
                if current_buttons.count() <= i:
                    continue

                button = current_buttons.nth(i)

                if not button.is_visible(timeout=2000):
                    continue

                # 如果还有文件，继续上传
                if len(uploaded_indices) < len(available_files):
                    file_to_upload = available_files[len(uploaded_indices)]
                    with self.page.expect_file_chooser() as fc_info:
                        try:
                            button.click(timeout=5000)
                        except Exception:
                            button.click(force=True)

                    fc_info.value.set_files([file_to_upload])
                    uploaded_indices.add(i)
                    logger.info(f"✅ 第 {i+1}/{button_count} 个字段已上传：{Path(file_to_upload).name}")
                    self.page.wait_for_timeout(800)

            except Exception as e:
                logger.warning(f"上传第 {i+1} 个附件失败（继续下一个）：{e}")
                continue

        logger.info(f"✅ 完成！共上传了 {len(uploaded_indices)} 个附件")
        self.page.wait_for_timeout(1000)  # 最后等待一下确保所有上传完成

    def upload_visa_attachments(self, country: str, file_paths: Sequence[Path]) -> None:
        """
        上传签证附件并点击确定提交
        """
        if not file_paths:
            raise ValueError("file_paths 为空，无法上传")

        dialog = self._open_upload_dialog()
        files = [str(Path(p)) for p in file_paths]
        logger.info(f"准备上传签证附件（country={country}）：{[Path(p).name for p in file_paths]}")

        # 尝试多种方式上传文件
        upload_input = dialog.locator('input[type="file"]').first
        if upload_input.count() > 0:
            # 方式1：直接设置文件到input元素
            upload_input.set_input_files(files)
        else:
            # 方式2：尝试多种文本匹配查找上传区域
            upload_area = None
            upload_texts = ["点击上传", "上传附件", "选择文件", "点击选择文件", "上传"]
            for text in upload_texts:
                area = dialog.get_by_text(text).first
                if area.count() > 0:
                    try:
                        if area.is_visible(timeout=1000):
                            upload_area = area
                            break
                    except Exception:
                        continue

            # 方式3：如果找不到文本，尝试通过class查找上传区域
            if upload_area is None:
                upload_area = dialog.locator(".el-upload, .upload-demo, [class*='upload']").first
                if upload_area.count() == 0:
                    raise AssertionError("无法找到上传区域")

            # 点击上传区域并设置文件
            with self.page.expect_file_chooser() as fc_info:
                try:
                    upload_area.click(timeout=5000)
                except Exception:
                    upload_area.click(force=True)
            fc_info.value.set_files(files)

        upload_list = dialog.locator(".el-upload-list li, .el-upload-list__item").first
        try:
            expect(upload_list).to_be_visible(timeout=15000)
        except Exception:
            pass

        remark = dialog.locator('textarea[placeholder*="备注"], input[placeholder*="备注"]').first
        if remark.count() > 0:
            try:
                remark.fill(f"AUTO_{self._country_code(country)}_{int(time.time())}")
            except Exception:
                pass

        ok = dialog.get_by_role("button", name="确 定")
        if ok.count() == 0:
            ok = dialog.get_by_role("button", name="确定")
        if ok.count() == 0:
            ok = dialog.get_by_text("确 定").first
        ok.first.click()
        expect(dialog).not_to_be_visible(timeout=20000)

        # 轻量等待：toast/页面刷新
        self.page.wait_for_timeout(800)

