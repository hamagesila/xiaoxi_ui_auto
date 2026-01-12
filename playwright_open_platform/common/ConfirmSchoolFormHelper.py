"""
确定申请院校（第2步）页面自动化助手

用于在小希留学平台八步流程中补齐“确定申请院校/定校信息”，以满足第3步“提交申请资料”的最终提交条件。

说明：该页面使用 ElementUI 组件（el-select/el-dialog），因此不应依赖原生 <select>。
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Optional

from playwright.sync_api import Page, expect

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ConfirmSchoolData:
    """新增申请院校所需的最小数据集（尽量触发页面自动回填）。"""

    country_tab: str = "澳大利亚"
    school_keyword: str = "悉尼大学"
    major_keyword: str = "Bachelor"
    entry_month: str = "2026-02"
    duration_prefer: str = "3"


class ConfirmSchoolFormHelper:
    """确定申请院校（第2步）页面助手类（同步 Playwright）。"""

    def __init__(self, page: Page):
        self.page = page

    def _close_any_dialog(self) -> None:
        try:
            close_btn = self.page.get_by_role("button", name="Close")
            if close_btn.count() > 0 and close_btn.first.is_visible(timeout=1000):
                close_btn.first.click()
                self.page.wait_for_timeout(300)
        except Exception:
            return

    def _ensure_on_confirm_school_step(self) -> None:
        self._close_any_dialog()
        # 第2步页面常见标识：新增申请院校按钮 / 尚未确定申请院校 文案
        expect(self.page.locator('button:has-text("新增申请院校"):visible')).to_be_visible(timeout=15000)

    def _select_country_tab_if_needed(self, country_tab: str) -> None:
        try:
            tab = self.page.locator("li").filter(has_text=country_tab).first
            if tab.is_visible(timeout=3000):
                try:
                    tab.click(timeout=3000)
                except Exception:
                    tab.click(force=True)
                self.page.wait_for_timeout(300)
        except Exception as e:
            logger.warning(f"切换国家Tab失败（将继续执行）：{e}")

    def _open_add_school_form(self) -> None:
        add_btn = self.page.locator('button:has-text("新增申请院校"):visible').first
        try:
            add_btn.click(timeout=5000)
        except Exception as e:
            logger.warning(f"常规点击“新增申请院校”失败，尝试强制点击：{e}")
            add_btn.click(force=True)
        # 实际页面常为“内嵌表单”，不一定有 el-dialog/el-drawer
        expect(self.page.locator('input[placeholder*="请查询或选择院校"]:visible').first).to_be_visible(timeout=15000)

    def _pick_first_dropdown_item(self, keyword: Optional[str] = None) -> None:
        dropdown = self.page.locator(".el-select-dropdown:visible").last
        expect(dropdown).to_be_visible(timeout=8000)
        items = dropdown.locator(".el-select-dropdown__item:not(.is-disabled)")
        expect(items.first).to_be_visible(timeout=5000)
        if keyword:
            target = items.filter(has_text=keyword)
            if target.count() > 0:
                target.first.click()
                return
        items.first.click()

    def _fill_entry_month(self, scope, entry_month: str) -> None:
        try:
            entry = scope.locator('input[placeholder*="选择年月"]').first
            expect(entry).to_be_visible(timeout=5000)
            entry.fill(entry_month)
            entry.press("Enter")
        except Exception as e:
            logger.warning(f"填写入学时间失败（将继续执行）：{e}")

    def _fill_duration(self, scope, duration_prefer: str) -> None:
        # 学制字段存在两种形态：可输入数字 / 下拉选项（由院校专业回填）
        try:
            # 优先：输入数字
            duration_input = scope.locator('input[placeholder*="输入数字"]')
            if duration_input.count() > 0 and duration_input.first.is_visible(timeout=1000):
                duration_input.first.fill(duration_prefer)
                return

            # 其次：下拉（通常 placeholder 为“请选择”）
            # 在“学制”标签所在的 form-item 中找第一个 el-select 输入框
            form_item = scope.locator(".el-form-item", has=scope.locator(".el-form-item__label", has_text="学制")).first
            select_input = form_item.locator(".el-select .el-input__inner").first
            if select_input.is_visible(timeout=2000):
                select_input.click()
                self.page.wait_for_timeout(200)
                self._pick_first_dropdown_item(keyword=duration_prefer)
        except Exception as e:
            logger.warning(f"填写学制失败（将继续执行）：{e}")

    def ensure_minimum_school_selection(self, data: ConfirmSchoolData) -> None:
        """
        若当前国家下尚未确定申请院校，则新增一个申请院校记录。
        """
        self._ensure_on_confirm_school_step()
        self._select_country_tab_if_needed(data.country_tab)

        empty_tip = self.page.get_by_text("尚未确定申请院校")
        if empty_tip.count() == 0 or not empty_tip.first.is_visible(timeout=1500):
            logger.info("已存在申请院校信息，跳过新增申请院校")
            return

        logger.info("检测到尚未确定申请院校，开始新增申请院校...")
        self._open_add_school_form()
        scope = self.page

        # 1) 选择院校
        school_box = scope.locator('input[placeholder*="请查询或选择院校"]:visible').first
        expect(school_box).to_be_visible(timeout=8000)
        school_box.click()
        self.page.wait_for_timeout(300)
        self._pick_first_dropdown_item(keyword=data.school_keyword)

        # 2) 选择专业（优先选择包含关键字的专业，否则选第一个）
        major_box = scope.locator('input[placeholder*="选择或输入专业"]:visible').first
        expect(major_box).to_be_visible(timeout=8000)
        major_box.click()
        self.page.wait_for_timeout(300)
        self._pick_first_dropdown_item(keyword=data.major_keyword)

        # 3) 入学时间 + 学制（其余必填项通常会由专业自动回填或有默认值）
        self._fill_entry_month(scope, data.entry_month)
        self._fill_duration(scope, data.duration_prefer)

        # 4) 确认保存
        ok_btn = scope.locator('button:has-text("确定"):visible').last
        ok_btn.click()
        # 保存后表单区域会刷新/收起
        try:
            expect(scope.locator('input[placeholder*="请查询或选择院校"]:visible').first).not_to_be_visible(timeout=15000)
        except Exception:
            pass

        # 5) 结果校验：不再出现“尚未确定申请院校”
        expect(self.page.get_by_text("尚未确定申请院校")).not_to_be_visible(timeout=20000)
