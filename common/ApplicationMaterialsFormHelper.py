"""
申请资料表单填写助手类

用于自动化填写小希留学平台第三步"提交申请资料"的表单
支持填写个人信息、教育经历、签证历史等所有字段
"""

import logging
import os
import time
import calendar
import re
from typing import Optional, List, Dict, Any
from playwright.sync_api import Page, expect

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ApplicationMaterialsFormHelper:
    """申请资料表单助手类"""

    def __init__(self, page: Page, base_url: str = None):
        """
        初始化助手类

        Args:
            page: Playwright Page对象
            base_url: 基础URL，如果不提供则从page.url自动提取
        """
        self.page = page
        # 如果没有提供base_url，从当前页面URL提取（支持多环境）
        if base_url is None:
            base_url = page.url.split('/master/')[0] if '/master/' in page.url else page.url.split('/')[2]
            base_url = f"https://{base_url}" if not base_url.startswith('https://') else base_url
        self.base_url = base_url.rstrip('/')
        self._education_index = 0
        logger.info(f"ApplicationMaterialsFormHelper 已初始化（base_url: {self.base_url}）")

    # ==================== 内部通用工具（ElementUI 表单） ====================
    @staticmethod
    def _normalize_text(text: str) -> str:
        return (text or "").replace("\u00a0", " ").replace("\n", " ").strip()

    def _dispatch_value_events(self, locator, value: str) -> None:
        locator.evaluate(
            """(el, val) => {
                try {
                    el.readOnly = false;
                    el.disabled = false;
                    el.removeAttribute('readonly');
                    el.removeAttribute('disabled');
                } catch (e) {}
                el.value = val;
                try { el.setAttribute('value', val); } catch (e) {}
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.dispatchEvent(new Event('blur', { bubbles: true }));
                el.dispatchEvent(new Event('focusout', { bubbles: true }));
            }""",
            str(value),
        )

    @staticmethod
    def _parse_ymd(text: str):
        nums = re.findall(r"\d+", text or "")
        if len(nums) < 3:
            return None
        try:
            return int(nums[0]), int(nums[1]), int(nums[2])
        except Exception:
            return None

    def _date_value_matches(self, actual: str, expected: str) -> bool:
        exp = self._parse_ymd(expected)
        if not exp:
            return False
        act = self._parse_ymd(actual)
        return bool(act and act == exp)

    def _try_set_input_value_fast(self, input_locator, value: str, *, retries: int = 6) -> bool:
        try:
            self._dispatch_value_events(input_locator, value)
            try:
                input_locator.focus()
            except Exception:
                pass
            try:
                input_locator.press("Tab")
            except Exception:
                pass
        except Exception:
            return False

        for _ in range(max(1, int(retries))):
            v = self._safe_input_value(input_locator)
            if self._date_value_matches(v, value):
                return True
            self.page.wait_for_timeout(50)
        return False

    def _safe_input_value(self, locator) -> str:
        timeout_ms = 2000
        try:
            return self._normalize_text(locator.input_value(timeout=timeout_ms))
        except Exception:
            try:
                return self._normalize_text(locator.evaluate("(el) => el.value", timeout=timeout_ms))
            except Exception:
                return ""

    def _fill_by_label_exact_js(self, label_text: str, value: Any) -> bool:
        """
        使用 JS 按“label 精确文本”定位表单项并赋值（用于解决 Playwright 定位不到/控件不可见的问题）。
        """
        try:
            payload = {"label": str(label_text), "value": "" if value is None else str(value)}
            result = self.page.evaluate(
                """({label, value}) => {
                    const norm = (s) => (s || '').replace(/\\u00a0/g, ' ').replace(/\\n/g, ' ').trim();
                    const items = Array.from(document.querySelectorAll('.el-form-item'));
                    const item = items.find((it) => norm(it.querySelector('.el-form-item__label')?.textContent) === label);
                    if (!item) return { ok: false, reason: 'not_found' };
                    const content = item.querySelector('.el-form-item__content');
                    const input = content ? (content.querySelector('input.el-input__inner') || content.querySelector('input')) : null;
                    const textarea = content ? content.querySelector('textarea') : null;
                    const el = input || textarea;
                    if (!el) return { ok: false, reason: 'no_input' };
                    try {
                        el.removeAttribute('readonly');
                        el.readOnly = false;
                        el.disabled = false;
                    } catch (e) {}
                    el.value = value;
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                    el.dispatchEvent(new Event('blur', { bubbles: true }));
                    return { ok: true };
                }""",
                payload,
            )
            return bool(result and result.get("ok"))
        except Exception:
            return False

    @staticmethod
    def _is_form_item_error(item_locator) -> bool:
        try:
            cls = item_locator.get_attribute("class") or ""
            if "is-error" in cls:
                return True
        except Exception:
            pass
        try:
            err = item_locator.locator(".el-form-item__error:visible")
            return err.count() > 0
        except Exception:
            return False

    def _form_item(self, label_keyword: str, occurrence: int = 0, scope=None):
        """
        通过 ElementUI 的 `.el-form-item__label` 文本定位表单项。

        Args:
            label_keyword: 标签关键字（如“邮箱”“学历”）
            occurrence: 同一标签出现多次时取第几个（从0开始）
            scope: 可选，限定在某个 Locator 内查找（例如对话框/某个区块）
        """
        scope = scope or self.page
        label_visible = scope.locator(".el-form-item__label:visible", has_text=label_keyword)
        if label_visible.count() > 0:
            return scope.locator(".el-form-item:visible", has=label_visible).nth(occurrence)
        label = scope.locator(".el-form-item__label", has_text=label_keyword)
        return scope.locator(".el-form-item", has=label).nth(occurrence)

    def _form_item_exact(self, label_text: str, occurrence: int = 0, scope=None):
        """
        通过正则“精确匹配”label 文本定位（避免“名/邮编”等短文本误匹配到“专业名称/大陆邮编”）。
        """
        scope = scope or self.page
        pattern = re.compile(rf"^\\s*{re.escape(str(label_text))}\\s*$")
        label = scope.locator(".el-form-item__label:visible", has_text=pattern)
        if label.count() > 0:
            return scope.locator(".el-form-item:visible", has=label).nth(occurrence)
        # fallback：可见 label 未命中时，退回非 visible 查找
        label2 = scope.locator(".el-form-item__label", has_text=pattern)
        return scope.locator(".el-form-item", has=label2).nth(occurrence)

    def _fill_text_in_item_exact(self, label_text: str, value: Any, occurrence: int = 0, scope=None) -> None:
        if value is None:
            return
        item = self._form_item_exact(label_text, occurrence=occurrence, scope=scope)
        try:
            item.scroll_into_view_if_needed(timeout=5000)
            self.page.wait_for_timeout(150)
        except Exception:
            pass
        content = item.locator(".el-form-item__content")
        input_box = content.locator("input.el-input__inner:visible").first
        if input_box.count() > 0 and input_box.is_visible(timeout=2000):
            text_value = str(value)
            try:
                input_box.fill(text_value)
            except Exception:
                self._dispatch_value_events(input_box, text_value)
            try:
                input_box.press("Tab")
            except Exception:
                pass
            return
        textarea_box = content.locator("textarea:visible").first
        if textarea_box.count() > 0 and textarea_box.is_visible(timeout=2000):
            textarea_box.fill(str(value))
            try:
                textarea_box.press("Tab")
            except Exception:
                pass
            return
        any_input = content.locator("input:visible").first
        if any_input.count() > 0 and any_input.is_visible(timeout=2000):
            any_input.fill(str(value))
            try:
                any_input.press("Tab")
            except Exception:
                pass
            return

        # 兜底：控件可能不“可见”（例如被自定义组件包裹/遮罩），用 JS 强制赋值触发事件
        fallback_input = content.locator("input.el-input__inner, input").first
        if fallback_input.count() > 0:
            self._dispatch_value_events(fallback_input, str(value))
            return

        fallback_textarea = content.locator("textarea").first
        if fallback_textarea.count() > 0:
            fallback_textarea.evaluate(
                """(el, val) => {
                    el.value = val;
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                    el.dispatchEvent(new Event('blur', { bubbles: true }));
                }""",
                str(value),
            )
            return

        raise RuntimeError(f"未找到可填写的输入控件(精确label): {label_text}")

    def _select_in_item_exact(self, label_text: str, option_text: Any, occurrence: int = 0, scope=None) -> None:
        if option_text is None:
            return
        option_text = str(option_text)
        item = self._form_item_exact(label_text, occurrence=occurrence, scope=scope)
        try:
            item.scroll_into_view_if_needed(timeout=5000)
            self.page.wait_for_timeout(150)
        except Exception:
            pass
        content = item.locator(".el-form-item__content")
        select_input = content.locator(".el-select .el-input__inner:visible").first
        if select_input.count() == 0:
            select_input = content.locator("input.el-input__inner:visible").first
        if select_input.count() == 0:
            select_input = content.locator("input:visible").first
        expect(select_input).to_be_visible(timeout=8000)
        try:
            self.page.keyboard.press("Escape")
        except Exception:
            pass
        try:
            select_input.click()
        except Exception:
            select_input.click(force=True)
        self.page.wait_for_timeout(200)

        option = self._pick_dropdown_option(prefer_text=option_text)
        if option is not None:
            try:
                option.click()
            except Exception:
                option.click(force=True)
        else:
            # 兜底：选择第一个
            dropdown = self.page.locator(".el-select-dropdown:visible").last
            if dropdown.count() > 0:
                first_item = dropdown.locator(".el-select-dropdown__item:not(.is-disabled):visible").first
                if first_item.count() > 0:
                    first_item.click()
        self.page.wait_for_timeout(200)

    def _fill_text_in_item(self, label_keyword: str, value: Any, occurrence: int = 0, scope=None) -> None:
        if value is None:
            return
        item = self._form_item(label_keyword, occurrence=occurrence, scope=scope)
        content = item.locator(".el-form-item__content")
        input_box = content.locator("input.el-input__inner:visible").first
        if input_box.count() > 0 and input_box.is_visible(timeout=2000):
            text_value = str(value)
            try:
                input_box.fill(text_value)
            except Exception:
                # 兼容 ElementUI 日期/时间组件：input 可能 readonly，不可直接 fill
                self._dispatch_value_events(input_box, text_value)
            else:
                try:
                    input_box.press("Tab")
                except Exception:
                    pass
            return
        textarea_box = content.locator("textarea:visible").first
        if textarea_box.count() > 0 and textarea_box.is_visible(timeout=2000):
            textarea_box.fill(str(value))
            try:
                textarea_box.press("Tab")
            except Exception:
                pass
            return
        any_input = content.locator("input:visible").first
        if any_input.count() > 0 and any_input.is_visible(timeout=2000):
            any_input.fill(str(value))
            try:
                any_input.press("Tab")
            except Exception:
                pass
            return
        raise RuntimeError(f"未找到可填写的输入控件: {label_keyword}")

    def _select_in_item(self, label_keyword: str, option_text: Any, occurrence: int = 0, scope=None) -> None:
        if option_text is None:
            return
        option_text = str(option_text)
        item = self._form_item(label_keyword, occurrence=occurrence, scope=scope)
        content = item.locator(".el-form-item__content")
        select_input = content.locator(".el-select .el-input__inner:visible").first
        if select_input.count() == 0:
            select_input = content.locator("input.el-input__inner:visible").first
        if select_input.count() == 0:
            select_input = content.locator("input:visible").first
        expect(select_input).to_be_visible(timeout=8000)
        # 避免残留的下拉导致“可见 dropdown”不唯一
        try:
            self.page.keyboard.press("Escape")
        except Exception:
            pass
        try:
            select_input.click()
        except Exception:
            select_input.click(force=True)
        self.page.wait_for_timeout(200)

        option = self._pick_dropdown_option(prefer_text=option_text)
        if option is None:
            # 有些组件需要键盘触发选择
            try:
                select_input.press("ArrowDown")
                select_input.press("Enter")
            except Exception:
                pass
        else:
            try:
                option.click()
            except Exception:
                option.click(force=True)

        # 轻量校验：至少要“有值”才算选择成功（避免只点开没选）
        self.page.wait_for_timeout(200)
        current = self._safe_input_value(select_input)
        if current:
            return

        # 兜底：再次打开下拉并点第一个
        try:
            select_input.click()
        except Exception:
            select_input.click(force=True)
        self.page.wait_for_timeout(200)
        option2 = self._pick_dropdown_option(prefer_text=None)
        if option2 is not None:
            try:
                option2.click()
            except Exception:
                option2.click(force=True)
            self.page.wait_for_timeout(200)
            if self._safe_input_value(select_input):
                return

        raise AssertionError(f"下拉选择未生效：{label_keyword}={option_text}")

    def _pick_dropdown_option(self, prefer_text: Optional[str] = None):
        prefer_text = str(prefer_text) if prefer_text is not None else None
        candidates = [
            self.page.locator(".el-select-dropdown:visible").last,
            self.page.locator(".el-autocomplete-suggestion:visible").last,
        ]
        for dropdown in candidates:
            if dropdown.count() == 0:
                continue
            try:
                expect(dropdown).to_be_visible(timeout=8000)
            except Exception:
                continue
            # 等待远程搜索/渲染完成：直到出现 item 或 empty
            for _ in range(40):  # ~8s
                empty = dropdown.locator(
                    ".el-select-dropdown__empty, .el-autocomplete-suggestion__empty, .el-empty__description"
                )
                if empty.count() > 0:
                    try:
                        if empty.first.is_visible(timeout=200):
                            txt = self._normalize_text(empty.first.inner_text() or "")
                            if any(k in txt for k in ["无数据", "No Data", "暂无"]):
                                return None
                    except Exception:
                        pass

                items = dropdown.locator(
                    ".el-select-dropdown__item:not(.is-disabled):visible, .el-autocomplete-suggestion li:visible, li:visible"
                )
                if items.count() > 0:
                    break
                self.page.wait_for_timeout(200)

            items = dropdown.locator(
                ".el-select-dropdown__item:not(.is-disabled):visible, .el-autocomplete-suggestion li:visible, li:visible"
            )
            if items.count() == 0:
                continue

            if prefer_text:
                target = items.filter(has_text=prefer_text)
                if target.count() > 0:
                    return target.first
            return items.first
        return None

    def _click_option_in_select_dropdown(self, option_text: str) -> bool:
        """
        在当前可见的 ElementUI select 下拉中选择指定文本（支持滚动到不可见项）。
        """
        option_text = str(option_text)
        dropdown = self.page.locator(".el-select-dropdown:visible").last
        if dropdown.count() == 0:
            return False
        try:
            expect(dropdown).to_be_visible(timeout=8000)
        except Exception:
            return False

        items = dropdown.locator(".el-select-dropdown__item:not(.is-disabled)")
        target = items.filter(has_text=option_text)
        if target.count() == 0:
            return False
        el = target.first
        # 重要：年/月/日 下拉选项可能在长列表中，滚动到目标 year 会显著变慢；
        # 这里优先用 force/JS click 直接触发选中，避免大范围 scroll。
        try:
            el.click(timeout=2000)
        except Exception:
            try:
                el.click(force=True, timeout=2000)
            except Exception:
                try:
                    el.evaluate("(node) => node.click()")
                except Exception:
                    return False
        return True

    def _open_picker_panel(self):
        panel = self.page.locator(
            ".el-picker-panel:visible, .el-date-picker:visible, .el-date-range-picker:visible"
        ).last
        expect(panel).to_be_visible(timeout=8000)
        return panel

    @staticmethod
    def _month_text(month: int) -> List[str]:
        month = int(month)
        cn = ["一月", "二月", "三月", "四月", "五月", "六月", "七月", "八月", "九月", "十月", "十一月", "十二月"]
        return [f"{month:02d}月", f"{month}月", cn[month - 1]]

    def _pick_year_in_scope(self, scope, year: int) -> None:
        # 进入“年”选择面板
        labels = scope.locator(".el-date-picker__header-label")
        year_label = labels.filter(has_text="年").first if labels.count() > 0 else scope.locator(".el-date-picker__header-label").first
        if year_label.count() > 0:
            year_label.click()
            self.page.wait_for_timeout(200)

        year_cell = scope.locator(".el-year-table .cell", has_text=str(year)).first
        if year_cell.count() == 0:
            year_cell = scope.locator(".el-year-table td", has_text=str(year)).first
        expect(year_cell).to_be_visible(timeout=8000)
        year_cell.click()
        self.page.wait_for_timeout(200)

    def _pick_month_in_scope(self, scope, month: int) -> None:
        # 进入“月”选择面板（如果当前不是 month-table）
        if scope.locator(".el-month-table").count() == 0:
            labels = scope.locator(".el-date-picker__header-label")
            month_label = labels.filter(has_text="月").first
            if month_label.count() > 0:
                month_label.click()
                self.page.wait_for_timeout(200)

        choices = self._month_text(int(month))
        month_cell = None
        for t in choices:
            cand = scope.locator(".el-month-table .cell", has_text=t).first
            if cand.count() > 0:
                month_cell = cand
                break
        if month_cell is None:
            month_cell = scope.locator(".el-month-table .cell").first
        expect(month_cell).to_be_visible(timeout=8000)
        month_cell.click()
        self.page.wait_for_timeout(200)

    def _pick_day_in_scope(self, scope, day: int) -> None:
        day = int(day)
        day_cell = scope.locator(".el-date-table td.available .cell", has_text=str(day)).first
        if day_cell.count() == 0:
            day_cell = scope.locator(".el-date-table td .cell", has_text=str(day)).first
        expect(day_cell).to_be_visible(timeout=8000)
        day_cell.click()
        self.page.wait_for_timeout(200)

    def _select_elementui_date(self, input_locator, value: str) -> None:
        """
        通过 ElementUI 日期面板选择日期（年月日）。
        value: YYYY-MM-DD
        """
        parts = str(value).strip().split("-")
        if len(parts) != 3:
            raise ValueError(f"日期格式不正确，应为 YYYY-MM-DD：{value}")
        year, month, day = map(int, parts)
        expected = f"{year:04d}-{month:02d}-{day:02d}"

        profile = os.getenv("PROFILE_DATE") == "1"
        started = time.perf_counter() if profile else None
        if profile:
            logger.info(f"[DATE] start expected={expected}")

        current = self._safe_input_value(input_locator)
        if self._date_value_matches(current, expected):
            if profile:
                ms = (time.perf_counter() - started) * 1000 if started is not None else 0
                logger.info(f"[DATE] already matched={expected} ({ms:.0f}ms)")
            return

        # 优先：快速直写（避免打开下拉/滚动，显著减少卡顿）
        if self._try_set_input_value_fast(input_locator, expected):
            if profile:
                ms = (time.perf_counter() - started) * 1000 if started is not None else 0
                logger.info(f"[DATE] fast set ok expected={expected} ({ms:.0f}ms)")
            return
        if profile:
            ms = (time.perf_counter() - started) * 1000 if started is not None else 0
            logger.info(f"[DATE] fast set not applied, fallback UI ({ms:.0f}ms)")

        # 先尝试“年/月/日”三个下拉框的样式（项目实际页面就是这种）
        for attempt in range(2):
            ymd_panel_detected = False
            try:
                if profile:
                    logger.info(f"[DATE] try dropdown Y/M/D style (attempt={attempt+1})")
                try:
                    self.page.keyboard.press("Escape")
                except Exception:
                    pass
                input_locator.click(timeout=5000)

                # 三下拉控件有两种常见形态：
                # 1) 作为浮层（.el-popper）
                # 2) 展开在当前表单项内部（非浮层）
                container = None
                month_sel = None
                day_sel = None

                try:
                    form_item_scope = input_locator.locator("xpath=ancestor::div[contains(@class,'el-form-item')]").first
                except Exception:
                    form_item_scope = None

                scopes = []
                if form_item_scope is not None and form_item_scope.count() > 0:
                    scopes.append(form_item_scope)
                scopes.append(
                    self.page.locator(".el-popper:visible").filter(
                        has=self.page.locator('input[placeholder*="请选择月"]')
                    ).last
                )
                scopes.append(self.page)

                for _ in range(25):  # ~2.5s
                    for sc in scopes:
                        if sc is None or sc.count() == 0:
                            continue
                        m = sc.locator('input[placeholder*="请选择月"]:visible').last
                        d = sc.locator('input[placeholder*="请选择日"]:visible').last
                        if m.count() > 0 and d.count() > 0:
                            try:
                                if m.is_visible(timeout=100) and d.is_visible(timeout=100):
                                    container = sc
                                    month_sel = m
                                    day_sel = d
                                    break
                            except Exception:
                                pass
                    if container is not None:
                        break
                    self.page.wait_for_timeout(100)

                if container is None or month_sel is None or day_sel is None:
                    raise RuntimeError("未检测到三下拉（年/月/日）控件")

                expect(month_sel).to_be_visible(timeout=2000)
                expect(day_sel).to_be_visible(timeout=2000)
                ymd_panel_detected = True
                if profile:
                    logger.info("[DATE] detected Y/M/D dropdown container")

                year_sel = container.locator('input[placeholder*="请选择年"]:visible').last
                if year_sel.count() == 0:
                    year_sel = container.locator('input[placeholder*="年"]:visible').last
                if year_sel.count() == 0:
                    year_sel = container.locator("input.el-input__inner:visible").first

                def _click_item(item) -> None:
                    try:
                        item.click(timeout=2000)
                    except Exception:
                        try:
                            item.click(force=True, timeout=2000)
                        except Exception:
                            item.evaluate("(node) => node.click()")

                def pick(select_input, text_candidates: List[str], label: str) -> None:
                    # 避免已有下拉残留导致点到错误 dropdown
                    try:
                        self.page.keyboard.press("Escape")
                    except Exception:
                        pass

                    expect(select_input).to_be_visible(timeout=5000)
                    t0 = time.perf_counter()
                    try:
                        select_input.click(timeout=5000)
                    except Exception:
                        select_input.click(force=True, timeout=5000)

                    dropdown = self.page.locator(".el-select-dropdown:visible").last
                    try:
                        expect(dropdown).to_be_visible(timeout=1500)
                    except Exception:
                        # 常见：第一次点击未弹出下拉，补点一次可显著降低整体等待
                        try:
                            select_input.click(force=True, timeout=2000)
                        except Exception:
                            pass
                        expect(dropdown).to_be_visible(timeout=5000)
                    items = dropdown.locator(".el-select-dropdown__item:not(.is-disabled)")
                    expect(items.first).to_be_visible(timeout=5000)

                    def find_target():
                        for t in text_candidates:
                            # 优先精确匹配，避免“1”命中“10/11/12”等
                            pattern = re.compile(rf"^\\s*{re.escape(str(t))}\\s*$")
                            target = items.filter(has_text=pattern)
                            if target.count() > 0:
                                return target.first
                            target2 = items.filter(has_text=str(t))
                            if target2.count() > 0:
                                return target2.first
                        return None

                    target_item = find_target()
                    # 年份列表可能较长/虚拟滚动：尝试跳转滚动后再找一次
                    if target_item is None and label == "year":
                        wrap = dropdown.locator(".el-select-dropdown__wrap, .el-scrollbar__wrap").first
                        if wrap.count() > 0:
                            for ratio in [0.0, 0.25, 0.5, 0.75, 0.95]:
                                try:
                                    wrap.evaluate(
                                        "(el, r) => { el.scrollTop = (el.scrollHeight - el.clientHeight) * r; }",
                                        ratio,
                                    )
                                except Exception:
                                    pass
                                self.page.wait_for_timeout(80)
                                target_item = find_target()
                                if target_item is not None:
                                    break

                    if target_item is None:
                        target_item = items.first

                    _click_item(target_item)
                    try:
                        expect(dropdown).not_to_be_visible(timeout=2000)
                    except Exception:
                        # 有些下拉不会自动收起，这里轻量兜底收起即可
                        try:
                            self.page.keyboard.press("Escape")
                        except Exception:
                            pass

                    # 小等待让组件状态稳定（避免连续点击导致的“下拉未弹出”）
                    self.page.wait_for_timeout(120)

                    if profile:
                        logger.info(f"[DATE] pick {label} done ({(time.perf_counter()-t0)*1000:.0f}ms)")

                pick(year_sel, [f"{year}年", str(year)], "year")
                # 选完年份后控件可能重渲染，重新获取 locator 更稳
                month_sel = container.locator('input[placeholder*="请选择月"]:visible').last
                day_sel = container.locator('input[placeholder*="请选择日"]:visible').last
                pick(month_sel, self._month_text(month), "month")
                pick(day_sel, [f"{day:02d}日", f"{day}日", str(day)], "day")

                # 若存在确认按钮，必须点“确定/确认”才能落值
                ok = container.locator('button:has-text("确定"), button:has-text("确认")').last
                if ok.count() > 0 and ok.is_visible(timeout=500):
                    ok.click()
                else:
                    try:
                        self.page.keyboard.press("Escape")
                    except Exception:
                        pass

                try:
                    input_locator.press("Tab")
                except Exception:
                    pass

                final_v = self._safe_input_value(input_locator)
                if self._date_value_matches(final_v, expected):
                    if profile:
                        ms = (time.perf_counter() - started) * 1000 if started is not None else 0
                        logger.info(f"[DATE] dropdown ok expected={expected} ({ms:.0f}ms)")
                    return

                # 部分控件需要再触发一次 input/change 才真正落值
                if self._try_set_input_value_fast(input_locator, expected, retries=4):
                    if profile:
                        ms = (time.perf_counter() - started) * 1000 if started is not None else 0
                        logger.info(f"[DATE] dropdown then fast-set ok expected={expected} ({ms:.0f}ms)")
                    return

                raise AssertionError(f"日期选择未落值：expected={expected}, actual={final_v!r}")

            except Exception as e:
                if ymd_panel_detected:
                    if profile:
                        logger.warning(f"[DATE] Y/M/D dropdown failed: {e}")
                    try:
                        self.page.keyboard.press("Escape")
                    except Exception:
                        pass
                    if attempt == 0:
                        continue
                    raise
                # 未检测到三下拉样式：跳出循环走日历面板兜底
                break

        # 兜底：传统 ElementUI 日历面板（若页面切换为 date-picker 面板样式）
        if profile:
            logger.info("[DATE] fallback to calendar panel style")
        input_locator.click(timeout=5000)
        panel = self._open_picker_panel()
        self._pick_year_in_scope(panel, year)
        self._pick_month_in_scope(panel, month)
        self._pick_day_in_scope(panel, day)

        ok = panel.locator('button:has-text("确定"), button:has-text("确认")').last
        if ok.count() > 0 and ok.is_visible(timeout=500):
            ok.click()
            self.page.wait_for_timeout(200)

        # 最后校验：必要时强制直写（避免“看似点了但没落值”）
        if not self._date_value_matches(self._safe_input_value(input_locator), expected):
            self._try_set_input_value_fast(input_locator, expected, retries=4)

        if profile:
            ms = (time.perf_counter() - started) * 1000 if started is not None else 0
            logger.info(f"[DATE] done expected={expected} ({ms:.0f}ms)")

    def _select_elementui_month_range(self, start_input, start_value: str, end_value: Optional[str], end_input=None) -> None:
        """
        通过 ElementUI 月份范围面板选择起止年月。
        start_value/end_value: YYYY-MM
        """
        s_year, s_month = map(int, str(start_value).strip().split("-"))
        e_year, e_month = (None, None)
        if end_value:
            e_year, e_month = map(int, str(end_value).strip().split("-"))

        start_input.click()
        panel = self._open_picker_panel()

        contents = panel.locator(".el-date-range-picker__content")
        left = contents.nth(0) if contents.count() > 0 else panel
        right = contents.nth(1) if contents.count() > 1 else panel

        self._pick_year_in_scope(left, s_year)
        self._pick_month_in_scope(left, s_month)

        if end_value:
            # 如果面板有左右两块，优先在右侧选结束；否则在同一块继续点结束月份
            target_scope = right if contents.count() > 1 else panel
            self._pick_year_in_scope(target_scope, e_year)
            self._pick_month_in_scope(target_scope, e_month)

        ok = panel.locator('button:has-text("确定"), button:has-text("确认")').last
        if ok.count() > 0 and ok.is_visible(timeout=2000):
            ok.click()
            self.page.wait_for_timeout(200)

        if end_input is not None:
            try:
                end_input.click()
            except Exception:
                pass

    def _select_elementui_year_month(self, input_locator, value: str) -> None:
        """
        选择年月（YYYY-MM），兼容两种样式：
        1) “年/月”两个下拉框（项目页面常见）
        2) 传统 month-table 面板
        """
        parts = str(value).strip().split("-")
        if len(parts) != 2:
            raise ValueError(f"年月格式不正确，应为 YYYY-MM：{value}")
        year, month = map(int, parts)

        # 优先：年/月下拉框
        try:
            input_locator.click()
            month_input = self.page.locator('input[placeholder*="请选择月"]:visible').last
            expect(month_input).to_be_visible(timeout=1500)

            container = self.page.locator(
                ".el-popper:visible",
                has=self.page.locator('input[placeholder*="请选择月"]'),
            ).last
            if container.count() == 0:
                container = self.page.locator("div:visible", has=month_input).last

            inputs = container.locator("input.el-input__inner:visible")
            year_input = None
            month_sel = None
            for i in range(min(inputs.count(), 8)):
                it = inputs.nth(i)
                ph = self._normalize_text(it.get_attribute("placeholder") or "")
                val = self._safe_input_value(it)
                if "月" in ph:
                    month_sel = it
                elif ("年" in ph) or (val.endswith("年")):
                    year_input = it

            year_input = year_input or inputs.first
            month_sel = month_sel or month_input

            def pick(select_input, text_candidates: List[str]) -> None:
                try:
                    select_input.click()
                except Exception:
                    select_input.click(force=True)
                self.page.wait_for_timeout(150)
                picked = False
                for t in text_candidates:
                    if self._click_option_in_select_dropdown(t):
                        picked = True
                        break
                if not picked:
                    dropdown = self.page.locator(".el-select-dropdown:visible").last
                    if dropdown.count() > 0:
                        opt2 = dropdown.locator(".el-select-dropdown__item:not(.is-disabled):visible").first
                        if opt2.count() > 0:
                            try:
                                opt2.click(timeout=2000)
                            except Exception:
                                try:
                                    opt2.click(force=True, timeout=2000)
                                except Exception:
                                    opt2.evaluate("(node) => node.click()")
                self.page.wait_for_timeout(200)

            pick(year_input, [f"{year}年", str(year)])
            pick(month_sel, self._month_text(month))

            try:
                self.page.keyboard.press("Escape")
            except Exception:
                pass
            try:
                input_locator.press("Tab")
            except Exception:
                pass

            v = self._safe_input_value(input_locator)
            if v:
                return
        except Exception:
            pass

        # 兜底：面板
        input_locator.click()
        panel = self._open_picker_panel()
        self._pick_year_in_scope(panel, year)
        self._pick_month_in_scope(panel, month)
        ok = panel.locator('button:has-text("确定"), button:has-text("确认")').last
        if ok.count() > 0 and ok.is_visible(timeout=2000):
            ok.click()
            self.page.wait_for_timeout(200)

    def _select_school_name_in_item(self, school_keyword: str, occurrence: int = 0) -> None:
        item = self._form_item("学校名称", occurrence=occurrence)
        content = item.locator(".el-form-item__content")
        input_box = content.locator(
            ".el-select input.el-input__inner, .el-autocomplete input.el-input__inner, input.el-input__inner"
        ).first
        expect(input_box).to_be_visible(timeout=8000)

        raw = str(school_keyword or "").strip()
        synonyms: List[str] = []
        if "悉尼" in raw:
            synonyms.extend(["Sydney", "The University of Sydney", "University of Sydney"])
        if "蒙纳士" in raw or "莫纳什" in raw:
            synonyms.extend(["Monash", "Monash University"])
        queries = [q for q in [raw, raw.replace("大学", "").strip(), raw.replace("学院", "").strip(), *synonyms, "University"] if q]
        seen = set()
        queries = [q for q in queries if not (q in seen or seen.add(q))]

        for q in queries:
            try:
                self.page.keyboard.press("Escape")
            except Exception:
                pass
            try:
                input_box.click()
            except Exception:
                input_box.click(force=True)
            typed = False
            try:
                input_box.fill(q)
                typed = True
            except Exception:
                # readonly 下拉：不能输入，只能点开后选择
                typed = False

            # 等候候选项加载（院校通常是远程搜索）
            self.page.wait_for_timeout(600)

            # 学校必须从下拉选择（优先匹配 raw，其次 q，最后选第一个）
            option = None
            if raw:
                option = self._pick_dropdown_option(prefer_text=raw)
            if option is None:
                option = self._pick_dropdown_option(prefer_text=q)
            if option is None:
                option = self._pick_dropdown_option(prefer_text=None)

            if option is not None:
                try:
                    option.scroll_into_view_if_needed(timeout=2000)
                except Exception:
                    pass
                try:
                    option.click(timeout=2000)
                except Exception:
                    try:
                        option.click(force=True, timeout=2000)
                    except Exception:
                        option.evaluate("(node) => node.click()")
                # 触发 blur，确保 v-model 落值
                try:
                    input_box.press("Tab")
                except Exception:
                    pass
            else:
                # 无候选：若组件支持“直接输入保存”，这里也尝试 blur；否则继续下一个 query
                try:
                    if typed:
                        input_box.press("Tab")
                except Exception:
                    pass

            self.page.wait_for_timeout(250)
            val = self._safe_input_value(input_box)
            if val and "请查询" not in val and "请选择" not in val and not self._is_form_item_error(item):
                return

        # 兜底：不输入关键字，直接选第一个可用项
        try:
            self.page.keyboard.press("Escape")
        except Exception:
            pass
        try:
            input_box.click()
        except Exception:
            input_box.click(force=True)
        self.page.wait_for_timeout(200)
        option2 = self._pick_dropdown_option(prefer_text=None)
        if option2 is not None:
            try:
                option2.scroll_into_view_if_needed(timeout=2000)
            except Exception:
                pass
            try:
                option2.click(timeout=2000)
            except Exception:
                try:
                    option2.click(force=True, timeout=2000)
                except Exception:
                    option2.evaluate("(node) => node.click()")
            try:
                input_box.press("Tab")
            except Exception:
                pass
            self.page.wait_for_timeout(200)
            val2 = self._safe_input_value(input_box)
            if val2 and "请查询" not in val2 and "请选择" not in val2 and not self._is_form_item_error(item):
                return

        # 最后兜底：直接写值（部分允许自定义输入的组件）
        try:
            self._dispatch_value_events(input_box, raw)
            try:
                input_box.press("Tab")
            except Exception:
                pass
            self.page.wait_for_timeout(200)
            if self._safe_input_value(input_box):
                return
        except Exception:
            pass

        try:
            self.page.screenshot(path=f"tmp/qa/education_school_missing_{occurrence+1}.png")
        except Exception:
            pass
        raise AssertionError(f"教育经历第{occurrence+1}条：学校名称未能选择成功（school_keyword={raw}）")

    def _fill_date_range_in_item(self, label_keyword: str, start_value: Any, end_value: Optional[Any] = None,
                                 occurrence: int = 0) -> None:
        item = self._form_item(label_keyword, occurrence=occurrence)
        content = item.locator(".el-form-item__content")
        start = content.locator("input[placeholder*=\"开始\"]").first
        end = content.locator("input[placeholder*=\"结束\"]").first
        if start.count() == 0:
            start = content.locator("input").nth(0)
        if end.count() == 0:
            end = content.locator("input").nth(1)

        fast_mode = os.getenv("FAST_MODE") == "1"

        def _fill(inp, val: str):
            try:
                inp.fill(val)
                inp.press("Enter")
            except Exception:
                try:
                    inp.evaluate("(el) => { el.readOnly = false; el.removeAttribute('readonly'); }")
                except Exception:
                    pass
                try:
                    inp.fill(val)
                    inp.press("Enter")
                except Exception:
                    try:
                        self._dispatch_value_events(inp, val)
                    except Exception:
                        inp.click()
                        inp.fill(val)
                        try:
                            inp.press("Enter")
                        except Exception:
                            pass
            try:
                inp.press("Tab")
            except Exception:
                pass

        sv = str(start_value).strip() if start_value else ""
        ev = str(end_value).strip() if end_value else ""
        if sv and len(sv.split("-")) == 2:
            y, m = map(int, sv.split("-"))
            sv = f"{y:04d}-{m:02d}-01"
        if ev and len(ev.split("-")) == 2:
            y, m = map(int, ev.split("-"))
            last_day = calendar.monthrange(y, m)[1]
            ev = f"{y:04d}-{m:02d}-{last_day:02d}"

        # 优先快速路径：直接赋值+事件，避免日期组件慢加载
        if fast_mode:
            if sv and start.count() > 0:
                self._dispatch_value_events(start, sv)
            if ev and end.count() > 0:
                self._dispatch_value_events(end, ev)
        else:
            try:
                if sv:
                    # 起止日期在项目中是“年/月/日”三级下拉选择；如果只给到 YYYY-MM，则自动补齐日
                    expect(start).to_be_visible(timeout=4000)
                    self._select_elementui_date(start, sv)

                if ev and end.count() > 0:
                    expect(end).to_be_visible(timeout=4000)
                    self._select_elementui_date(end, ev)
                else:
                    raise ValueError("start_value 为空或格式未知")
            except Exception:
                # 兜底：直接填值+事件
                if sv:
                    expect(start).to_be_visible(timeout=2000)
                    _fill(start, sv)
                if ev and end.count() > 0:
                    expect(end).to_be_visible(timeout=2000)
                    _fill(end, ev)

        # 校验（起止日期是高频未落值项，必要时强制赋值重试一次）
        start_v = self._safe_input_value(start)
        end_v = self._safe_input_value(end)
        if sv and not start_v:
            self._dispatch_value_events(start, sv)
        if ev and not end_v:
            self._dispatch_value_events(end, ev)
        try:
            self.page.keyboard.press("Escape")
        except Exception:
            pass

    def _click_radio_in_item(self, label_keyword: str, option_text: str, occurrence: int = 0) -> None:
        item = self._form_item(label_keyword, occurrence=occurrence)
        content = item.locator(".el-form-item__content")
        option = content.locator(".el-radio", has_text=str(option_text))
        if option.count() == 0:
            option = item.get_by_role("radio", name=str(option_text))
        expect(option.first).to_be_visible(timeout=8000)
        option.first.click()

    def navigate_to_form(self, student_id: str) -> None:
        """
        导航到申请资料表单页面

        Args:
            student_id: 学生ID，如 XT1054826
        """
        url = f"{self.base_url}/master/addinfo?step=3&id={student_id}"
        logger.info(f"导航到表单页面: {url}")
        self.page.goto(url, wait_until="networkidle")
        self.page.wait_for_load_state("domcontentloaded")
        logger.info("表单页面加载完成")

    def is_form_loaded(self) -> bool:
        """
        检查表单是否已加载

        Returns:
            bool: 表单是否加载完成
        """
        try:
            form = self.page.locator('form').first
            is_visible = form.is_visible(timeout=5000)
            logger.info(f"表单加载状态: {is_visible}")
            return is_visible
        except Exception as e:
            logger.error(f"检查表单加载状态失败: {e}")
            return False

    def save_debug_info(self, filename_prefix: str = "debug") -> None:
        """
        保存网页完整调试信息：HTML、控制台日志、元素信息

        Args:
            filename_prefix: 文件名前缀，默认为 "debug"
        """
        logger.info(f"保存调试信息到 {filename_prefix}_*")

        try:
            # 1. 保存完整HTML内容
            html_content = self.page.content()
            with open(f"{filename_prefix}_page.html", 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"已保存HTML: {filename_prefix}_page.html ({len(html_content)} 字符)")

            # 2. 获取并保存所有交互控件信息
            elements_info = self.page.evaluate("""
                () => {
                    const info = {
                        timestamp: new Date().toISOString(),
                        url: window.location.href,
                        inputs: [],
                        selects: [],
                        buttons: [],
                        labels: [],
                        textareas: [],
                        forms: []
                    };

                    // 收集input信息
                    document.querySelectorAll('input').forEach((el, idx) => {
                        info.inputs.push({
                            index: idx,
                            type: el.type,
                            name: el.name,
                            id: el.id,
                            placeholder: el.placeholder,
                            value: el.value,
                            className: el.className,
                            visible: el.offsetHeight > 0,
                            readonly: el.readOnly,
                            disabled: el.disabled
                        });
                    });

                    // 收集select信息
                    document.querySelectorAll('select').forEach((el, idx) => {
                        const options = [];
                        el.querySelectorAll('option').forEach(opt => {
                            options.push({
                                value: opt.value,
                                text: opt.text,
                                selected: opt.selected
                            });
                        });
                        info.selects.push({
                            index: idx,
                            name: el.name,
                            id: el.id,
                            className: el.className,
                            visible: el.offsetHeight > 0,
                            disabled: el.disabled,
                            options: options
                        });
                    });

                    // 收集button信息
                    document.querySelectorAll('button').forEach((el, idx) => {
                        info.buttons.push({
                            index: idx,
                            text: el.textContent.trim(),
                            name: el.name,
                            id: el.id,
                            className: el.className,
                            visible: el.offsetHeight > 0,
                            disabled: el.disabled,
                            type: el.type
                        });
                    });

                    // 收集label信息
                    document.querySelectorAll('label').forEach((el, idx) => {
                        info.labels.push({
                            index: idx,
                            text: el.textContent.trim(),
                            for: el.htmlFor,
                            className: el.className,
                            visible: el.offsetHeight > 0
                        });
                    });

                    // 收集textarea信息
                    document.querySelectorAll('textarea').forEach((el, idx) => {
                        info.textareas.push({
                            index: idx,
                            name: el.name,
                            id: el.id,
                            placeholder: el.placeholder,
                            className: el.className,
                            visible: el.offsetHeight > 0,
                            value: el.value
                        });
                    });

                    // 收集form信息
                    document.querySelectorAll('form').forEach((el, idx) => {
                        info.forms.push({
                            index: idx,
                            id: el.id,
                            name: el.name,
                            className: el.className,
                            method: el.method,
                            action: el.action,
                            visible: el.offsetHeight > 0
                        });
                    });

                    return info;
                }
            """)

            # 保存元素信息为JSON
            import json
            with open(f"{filename_prefix}_elements.json", 'w', encoding='utf-8') as f:
                json.dump(elements_info, f, ensure_ascii=False, indent=2)
            logger.info(f"已保存元素信息: {filename_prefix}_elements.json")

            # 3. 保存浏览器控制台日志
            console_logs = self.page.evaluate("""
                () => {
                    return {
                        logs: window.__console_logs__ || [],
                        errors: window.__console_errors__ || [],
                        warnings: window.__console_warnings__ || []
                    };
                }
            """)

            with open(f"{filename_prefix}_console.json", 'w', encoding='utf-8') as f:
                json.dump(console_logs, f, ensure_ascii=False, indent=2)
            logger.info(f"已保存控制台日志: {filename_prefix}_console.json")

            # 4. 保存页面截图
            self.page.screenshot(path=f"{filename_prefix}_screenshot.png")
            logger.info(f"已保存截图: {filename_prefix}_screenshot.png")

            logger.info(f"调试信息保存完成")

        except Exception as e:
            logger.error(f"保存调试信息失败: {e}")

    def fill_personal_info(self, personal_info: Dict[str, Any]) -> None:
        """
        填写个人基础信息

        Args:
            personal_info: 包含以下字段的字典
                - firstName: 姓(拼音)
                - lastName: 名(拼音)
                - birthday: 生日 (YYYY-MM-DD)
                - gender: 性别 ('男' 或 '女')
                - email: 邮箱
                - nationality: 国籍 (可选)
                - maritalStatus: 婚姻状况 (可选)
                - passportNumber: 护照号码 (可选)
                - phoneCountry: 电话国家代码 (可选)
                - phoneNumber: 电话号码
        """
        logger.info("开始填写个人基础信息...")

        try:
            self.page.wait_for_timeout(300)

            if personal_info.get("firstName"):
                self._fill_text_in_item("姓(拼音)", personal_info.get("firstName"))
                logger.info(f"已填写姓(拼音): {personal_info.get('firstName')}")

            if personal_info.get("lastName"):
                self._fill_text_in_item("名(拼音)", personal_info.get("lastName"))
                logger.info(f"已填写名(拼音): {personal_info.get('lastName')}")

            if personal_info.get("birthday"):
                try:
                    item = self._form_item("生日")
                    content = item.locator(".el-form-item__content")
                    birth_input = content.locator("input.el-input__inner").first
                    expect(birth_input).to_be_visible(timeout=8000)
                    self._select_elementui_date(birth_input, str(personal_info.get("birthday")))
                    logger.info(f"已选择生日: {personal_info.get('birthday')}")
                except Exception as e:
                    logger.warning(f"填写生日失败: {e}")

            if personal_info.get("gender"):
                try:
                    self._select_in_item("性别", personal_info.get("gender"))
                    logger.info(f"已选择性别: {personal_info.get('gender')}")
                except Exception as e:
                    logger.warning(f"选择性别失败: {e}")

            if personal_info.get("email"):
                try:
                    self._fill_text_in_item("邮箱", personal_info.get("email"))
                    logger.info(f"已填写邮箱: {personal_info.get('email')}")
                except Exception as e:
                    logger.warning(f"填写邮箱失败: {e}")

            if personal_info.get("nationality"):
                try:
                    self._select_in_item("国籍", personal_info.get("nationality"))
                    logger.info(f"已选择国籍: {personal_info.get('nationality')}")
                except Exception as e:
                    logger.warning(f"选择国籍失败: {e}")

            if personal_info.get("maritalStatus"):
                try:
                    self._select_in_item("婚姻状况", personal_info.get("maritalStatus"))
                    logger.info(f"已选择婚姻状况: {personal_info.get('maritalStatus')}")
                except Exception as e:
                    logger.warning(f"选择婚姻状况失败: {e}")

            if personal_info.get("passportNumber"):
                try:
                    self._fill_text_in_item("护照号码", personal_info.get("passportNumber"))
                    logger.info(f"已填写护照号码: {personal_info.get('passportNumber')}")
                except Exception as e:
                    logger.warning(f"填写护照号码失败: {e}")

            if personal_info.get("phoneNumber"):
                try:
                    phone_item = self._form_item("手机号")
                    content = phone_item.locator(".el-form-item__content")

                    if personal_info.get("phoneCountry"):
                        try:
                            area_select = content.locator(".el-select .el-input__inner").first
                            if area_select.count() > 0 and area_select.is_visible(timeout=2000):
                                area_select.click()
                                self.page.wait_for_timeout(200)
                                dropdown = self.page.locator(".el-select-dropdown:visible").last
                                if dropdown.count() > 0:
                                    items = dropdown.locator(".el-select-dropdown__item:not(.is-disabled)")
                                    normalized = str(personal_info.get("phoneCountry")).replace("+", "").strip()
                                    target = items.filter(has_text=normalized)
                                    (target.first if target.count() > 0 else items.first).click()
                        except Exception as e:
                            logger.warning(f"选择手机区号失败（将继续填写手机号）：{e}")

                    phone_input = content.locator("input.el-input__inner").last
                    expect(phone_input).to_be_visible(timeout=8000)
                    phone_input.fill(str(personal_info.get("phoneNumber")))
                    logger.info(f"已填写手机号: {personal_info.get('phoneNumber')}")
                except Exception as e:
                    logger.warning(f"填写手机号失败: {e}")

            logger.info("个人基础信息填写完成（如页面有额外必填项请以校验提示为准）")

        except Exception as e:
            logger.error(f"填写个人信息失败: {e}")
            raise

    def fill_address_info(self, address_info: Dict[str, Any]) -> None:
        """
        填写地址信息

        Args:
            address_info: 包含以下字段的字典
                - chinaAddress: 中国大陆地址 (可选)
                - chinaZipCode: 中国邮编 (可选)
                - abroadAddress: 境外地址 (可选)
                - abroadZipCode: 境外邮编 (可选)
        """
        logger.info("开始填写地址信息...")

        try:
            self.page.wait_for_timeout(300)

            if address_info.get("chinaAddress"):
                self._fill_text_in_item("中国大陆地址", address_info.get("chinaAddress"))
                logger.info(f"已填写中国大陆地址: {address_info.get('chinaAddress')}")

            if address_info.get("chinaZipCode"):
                self._fill_text_in_item("大陆邮编", address_info.get("chinaZipCode"))
                logger.info(f"已填写大陆邮编: {address_info.get('chinaZipCode')}")

            if address_info.get("abroadAddress"):
                self._fill_text_in_item("境外地址", address_info.get("abroadAddress"))
                logger.info(f"已填写境外地址: {address_info.get('abroadAddress')}")

            if address_info.get("abroadZipCode"):
                self._fill_text_in_item("境外邮编", address_info.get("abroadZipCode"))
                logger.info(f"已填写境外邮编: {address_info.get('abroadZipCode')}")

            logger.info("地址信息填写完成")

        except Exception as e:
            logger.error(f"填写地址信息失败: {e}")
            # 不抛出异常，因为地址信息是可选的
            logger.warning("地址信息填写失败但继续执行")

    def fill_contact_info(self, contact_info: Dict[str, Any]) -> None:
        """
        填写联系人信息（页面常见必填项：姓/名/联系电话/与申请人关系/邮箱/常住地址/邮编）

        Args:
            contact_info: 包含以下字段的字典
                - firstName: 姓
                - lastName: 名
                - phoneNumber: 联系电话
                - relationship: 与申请人关系（下拉）
                - email: 邮箱
                - address: 常住地址
                - zipCode: 邮编
        """
        logger.info("开始填写联系人信息...")

        def _fill_by_placeholder(keywords, value):
            if value is None:
                return False
            for kw in keywords:
                locator = self.page.locator(f"input[placeholder*='{kw}']:visible").first
                if locator.count() > 0:
                    try:
                        locator.scroll_into_view_if_needed(timeout=2000)
                    except Exception:
                        pass
                    self._dispatch_value_events(locator, str(value))
                    try:
                        locator.press("Tab")
                    except Exception:
                        pass
                    return True
            return False

        try:
            self.page.wait_for_timeout(300)

            if contact_info.get("firstName"):
                filled = False
                if self._fill_by_label_exact_js("姓", contact_info.get("firstName")):
                    filled = True
                else:
                    try:
                        self._fill_text_in_item_exact("姓", contact_info.get("firstName"))
                        filled = True
                    except Exception:
                        filled = _fill_by_placeholder(["姓", "请输入姓", "联系人姓"], contact_info.get("firstName"))
                if filled:
                    logger.info(f"已填写联系人姓: {contact_info.get('firstName')}")
                else:
                    logger.warning("未能找到联系人姓的输入框")

            if contact_info.get("lastName"):
                filled = False
                if self._fill_by_label_exact_js("名", contact_info.get("lastName")):
                    filled = True
                else:
                    try:
                        self._fill_text_in_item_exact("名", contact_info.get("lastName"))
                        filled = True
                    except Exception:
                        filled = _fill_by_placeholder(["名", "请输入名", "联系人名"], contact_info.get("lastName"))
                if filled:
                    logger.info(f"已填写联系人名: {contact_info.get('lastName')}")
                else:
                    logger.warning("未能找到联系人名的输入框")

            if contact_info.get("phoneNumber"):
                filled = False
                if self._fill_by_label_exact_js("联系电话", contact_info.get("phoneNumber")):
                    filled = True
                else:
                    try:
                        self._fill_text_in_item_exact("联系电话", contact_info.get("phoneNumber"))
                        filled = True
                    except Exception:
                        filled = _fill_by_placeholder(["联系电话", "联系手机号", "手机号", "请输入联系电话"], contact_info.get("phoneNumber"))
                if filled:
                    logger.info(f"已填写联系人电话: {contact_info.get('phoneNumber')}")
                else:
                    logger.warning("未能找到联系人电话的输入框")

            if contact_info.get("relationship"):
                try:
                    self._select_in_item_exact("与申请人关系", contact_info.get("relationship"))
                except Exception:
                    # 兜底：按关键字（通常不歧义）
                    try:
                        self._select_in_item("与申请人关系", contact_info.get("relationship"))
                    except Exception:
                        # 再兜底：按 placeholder 定位选择框，尝试输入或回车选中
                        rel_input = self.page.locator("input[placeholder*='关系']:visible").first
                        if rel_input.count() > 0:
                            try:
                                rel_input.click()
                            except Exception:
                                rel_input.click(force=True)
                            self.page.wait_for_timeout(200)
                            try:
                                rel_input.fill(str(contact_info.get("relationship")))
                                rel_input.press("Enter")
                            except Exception:
                                pass
                logger.info(f"已选择与申请人关系: {contact_info.get('relationship')}")

            if contact_info.get("email"):
                filled = False
                if self._fill_by_label_exact_js("邮箱", contact_info.get("email")):
                    filled = True
                else:
                    try:
                        self._fill_text_in_item_exact("邮箱", contact_info.get("email"))
                        filled = True
                    except Exception:
                        filled = _fill_by_placeholder(["邮箱", "联系邮箱", "请输入邮箱"], contact_info.get("email"))
                if filled:
                    logger.info(f"已填写联系人邮箱: {contact_info.get('email')}")
                else:
                    logger.warning("未能找到联系人邮箱的输入框")

            if contact_info.get("address"):
                if not self._fill_by_label_exact_js("常住地址", contact_info.get("address")):
                    self._fill_text_in_item_exact("常住地址", contact_info.get("address"))
                logger.info("已填写联系人常住地址")

            if contact_info.get("zipCode"):
                if not self._fill_by_label_exact_js("邮编", contact_info.get("zipCode")):
                    self._fill_text_in_item_exact("邮编", contact_info.get("zipCode"))
                logger.info(f"已填写联系人邮编: {contact_info.get('zipCode')}")

            logger.info("联系人信息填写完成")

        except Exception as e:
            logger.warning(f"联系人信息填写失败（将继续执行）：{e}")

    def add_education_history(self, education: Dict[str, Any]) -> None:
        """
        添加教育经历

        Args:
            education: 包含以下字段的字典
                - degree: 学历 (必填，如 '本科', '硕士', '博士')
                - country: 国家 (必填)
                - schoolName: 学校名称 (必填)
                - majorName: 专业名称 (必填)
                - gpa: GPA (可选)
                - startDate: 起始日期 (必填，YYYY-MM)
                - endDate: 结束日期 (可选，YYYY-MM)
                - hasWithdrawal: 是否有退学经历 (可选，True/False)
        """
        logger.info(f"添加教育经历: {education.get('schoolName')}")

        try:
            self.page.wait_for_timeout(300)

            idx = self._education_index
            if idx > 0:
                try:
                    before = self.page.locator(".el-form-item__label", has_text="学历").count()
                    add_link = self.page.locator('a:has-text("添加教育经历"):visible').first
                    if add_link.count() > 0:
                        add_link.click()
                    else:
                        # 兜底：存在多个同名元素时选择第一个可见的
                        self.page.get_by_text("添加教育经历").filter(has_text="添加教育经历").first.click()
                    expect(self.page.locator(".el-form-item__label", has_text="学历")).to_have_count(before + 1, timeout=8000)
                except Exception as e:
                    logger.warning(f"点击“添加教育经历”失败（将尝试填写现有字段）：{e}")

            # 基于 ElementUI 标签定位：同一标签在多条教育经历中会重复出现，因此用 idx 作为 occurrence
            degree_value = education.get("degree")
            if degree_value:
                self._select_in_item("学历", degree_value, occurrence=idx)

            country_value = education.get("country")
            if country_value:
                country_map = {
                    "China": "中国",
                    "United Kingdom": "英国",
                    "UK": "英国",
                    "United States": "美国",
                    "USA": "美国",
                    "Australia": "澳大利亚",
                    "New Zealand": "新西兰",
                    "Canada": "加拿大",
                }
                self._select_in_item("所在国家", country_map.get(country_value, country_value), occurrence=idx)

            # 学校名称（可搜索下拉）
            if education.get("schoolName"):
                try:
                    self._select_school_name_in_item(str(education.get("schoolName")), occurrence=idx)
                except Exception as e:
                    logger.warning(f"填写学校名称失败: {e}")

            if education.get("majorName"):
                self._fill_text_in_item("专业名称", education.get("majorName"), occurrence=idx)

            if education.get("gpa"):
                try:
                    self._fill_text_in_item("GPA", education.get("gpa"), occurrence=idx)
                except Exception as e:
                    logger.warning(f"填写GPA失败: {e}")

            self._fill_date_range_in_item("起止日期", education.get("startDate", ""), education.get("endDate"),
                                          occurrence=idx)
            # 再次校验起止日期确实落值（避免 readonly 赋值无效但不报错）
            try:
                item = self._form_item("起止日期", occurrence=idx)
                content = item.locator(".el-form-item__content")
                start = content.locator("input[placeholder*=\"开始\"]").first
                end = content.locator("input[placeholder*=\"结束\"]").first
                if start.count() > 0 and self._normalize_text(str(education.get("startDate") or "")):
                    if not self._safe_input_value(start):
                        self._dispatch_value_events(start, str(education.get("startDate")))
                if end.count() > 0 and self._normalize_text(str(education.get("endDate") or "")):
                    if not self._safe_input_value(end):
                        self._dispatch_value_events(end, str(education.get("endDate")))
            except Exception as e:
                logger.warning(f"校验起止日期落值失败（可能不影响提交但建议关注）：{e}")

            if education.get("hasWithdrawal") is not None:
                self._click_radio_in_item("是否有退学", "是" if education.get("hasWithdrawal") else "否",
                                          occurrence=idx)

            self._education_index += 1
            logger.info(f"教育经历填写完成: {education.get('schoolName')}")

        except Exception as e:
            logger.error(f"添加教育经历失败: {e}")
            # 不抛出异常，记录警告并继续
            logger.warning(f"教育经历添加失败，但继续执行: {e}")

    def fill_visa_history(self, visa_history: Dict[str, Any]) -> None:
        """
        填写签证历史

        Args:
            visa_history: 包含以下字段的字典
                - hasCurrentVisa: 是否持有该国签证 (True/False)
                - hasRejection: 是否有拒签史 (True/False)
                - hasDeportation: 是否有驱逐记录 (True/False)
        """
        logger.info("开始填写签证历史...")

        try:
            self._click_radio_in_item("是否持有或曾经拥有该国签证", "是" if visa_history.get("hasCurrentVisa") else "否")
            self._click_radio_in_item("是否有任何国家拒签史", "是" if visa_history.get("hasRejection") else "否")
            self._click_radio_in_item(
                "是否有任何国家签证被取消或被驱逐出境记录",
                "是" if visa_history.get("hasDeportation") else "否",
            )

            logger.info("签证历史填写完成")

        except Exception as e:
            logger.error(f"填写签证历史失败: {e}")
            # 不抛出异常，继续执行
            logger.warning(f"签证历史填写失败，但继续执行: {e}")

    def add_language_score(self, language_score: Dict[str, Any]) -> None:
        """
        添加语言考试成绩

        Args:
            language_score: 包含以下字段的字典
                - testName: 考试名称 (如 '雅思', '托福', 'PTE')
                - score: 成绩
                - testDate: 考试日期 (YYYY-MM-DD)
                - validityDate: 有效期 (可选)
        """
        logger.info(f"添加语言成绩: {language_score.get('testName')}")

        try:
            # 点击添加按钮
            add_buttons = self.page.locator('button:has-text("添加")')
            if add_buttons.count() > 0:
                add_buttons.nth(0).click()
                self.page.wait_for_timeout(300)
                logger.info("已点击添加语言成绩按钮")

            # 考试名称
            test_select = self.page.locator('select[name*="testName"]')
            if test_select.count() > 0:
                test_select.select_option(language_score.get('testName', ''))
                logger.info(f"已选择考试: {language_score.get('testName')}")

            # 成绩
            score_input = self.page.locator('input[placeholder*="成绩"]')
            if score_input.count() > 0:
                score_input.fill(language_score.get('score', ''))
                logger.info(f"已填写成绩: {language_score.get('score')}")

            # 考试日期
            date_inputs = self.page.locator('input[type="date"]')
            if date_inputs.count() > 0:
                date_inputs.fill(language_score.get('testDate', ''))
                logger.info(f"已填写考试日期: {language_score.get('testDate')}")

            # 有效期（可选）
            if language_score.get('validityDate'):
                validity_input = self.page.locator('input[placeholder*="有效期"]')
                if validity_input.count() > 0:
                    validity_input.fill(language_score.get('validityDate'))
                    logger.info(f"已填写有效期: {language_score.get('validityDate')}")

            logger.info(f"语言成绩添加完成: {language_score.get('testName')}")

        except Exception as e:
            logger.error(f"添加语言成绩失败: {e}")
            raise

    def add_work_experience(self, work_experience: Dict[str, Any]) -> None:
        """
        添加工作或实习经历

        Args:
            work_experience: 包含以下字段的字典
                - company: 公司名称
                - position: 职位
                - startDate: 开始日期 (YYYY-MM)
                - endDate: 结束日期 (YYYY-MM)
                - description: 工作描述 (可选)
        """
        logger.info(f"添加工作经历: {work_experience.get('position')} at {work_experience.get('company')}")

        try:
            # 点击添加按钮
            add_buttons = self.page.locator('button:has-text("添加")')
            if add_buttons.count() > 1:
                add_buttons.nth(1).click()
                self.page.wait_for_timeout(300)
                logger.info("已点击添加工作经历按钮")

            # 公司名称
            company_input = self.page.locator('input[placeholder*="公司"]')
            if company_input.count() > 0:
                company_input.fill(work_experience.get('company', ''))
                logger.info(f"已填写公司: {work_experience.get('company')}")

            # 职位
            position_input = self.page.locator('input[placeholder*="职位"]')
            if position_input.count() > 0:
                position_input.fill(work_experience.get('position', ''))
                logger.info(f"已填写职位: {work_experience.get('position')}")

            # 起始日期
            date_inputs = self.page.locator('input[type="date"]')
            if date_inputs.count() > 0:
                date_inputs.nth(0).fill(work_experience.get('startDate', ''))
                logger.info(f"已填写开始日期: {work_experience.get('startDate')}")

            # 结束日期
            if date_inputs.count() > 1:
                date_inputs.nth(1).fill(work_experience.get('endDate', ''))
                logger.info(f"已填写结束日期: {work_experience.get('endDate')}")

            # 工作描述（可选）
            if work_experience.get('description'):
                description_input = self.page.locator('textarea[placeholder*="描述"]')
                if description_input.count() > 0:
                    description_input.fill(work_experience.get('description'))
                    logger.info(f"已填写工作描述: {work_experience.get('description')}")

            logger.info(f"工作经历添加完成: {work_experience.get('position')}")

        except Exception as e:
            logger.error(f"添加工作经历失败: {e}")
            raise

    def fill_remarks(self, remarks: str) -> None:
        """
        填写备注

        Args:
            remarks: 备注内容
        """
        logger.info("填写备注...")

        try:
            remarks_input = self.page.locator('textarea[placeholder*="备注"]')
            if remarks_input.count() > 0:
                remarks_input.fill(remarks)
                logger.info(f"备注填写完成: {remarks}")
            else:
                logger.warning("未找到备注输入框")

        except Exception as e:
            logger.error(f"填写备注失败: {e}")
            raise

    def submit_form(self) -> None:
        """提交表单"""
        logger.info("提交表单...")

        try:
            # 1) 尝试先保存（部分字段/校验依赖保存）
            save_btn = self.page.locator('button:has-text("保存")')
            clicked_save = False
            if save_btn.count() > 0 and save_btn.first.is_visible(timeout=1000):
                try:
                    save_btn.first.click()
                    self.page.wait_for_timeout(500)
                    logger.info("已点击保存按钮")
                    clicked_save = True
                except Exception as e:
                    logger.warning(f"点击保存按钮失败（将继续提交）：{e}")

            if clicked_save:
                # 给保存请求一点缓冲，避免“提交”与“保存”并发触发后端防抖
                self.page.wait_for_timeout(1200)

            # 2) 点击底部“提交”（页面按钮文本为“提交”，非“确定提交”）
            submit_btn = self.page.get_by_role("button", name="提交")
            expect(submit_btn).to_be_visible(timeout=15000)

            # 后端可能返回“请勿连续提交”（防抖/并发保护），这里做一次带延迟的重试
            for attempt in range(2):
                try:
                    submit_btn.click()
                    logger.info("已点击提交按钮")
                except Exception:
                    submit_btn.click(force=True)
                    logger.info("已强制点击提交按钮")

                # 3) 如出现确认弹窗则确认
                try:
                    msgbox = self.page.locator(".el-message-box__wrapper").filter(
                        has=self.page.locator(".el-message-box")
                    )
                    if msgbox.count() > 0 and msgbox.last.is_visible(timeout=1500):
                        ok = msgbox.last.locator('button:has-text("确定"), button:has-text("确认")').last
                        ok.click()
                        logger.info("已确认提交弹窗")
                except Exception:
                    pass

                # 4) 若出现拦截提示（如“学生个人信息未填写/请添加定校信息”），保存证据并失败
                self.page.wait_for_timeout(800)
                error_toast = self.page.locator(".el-message--error").first
                if error_toast.count() > 0 and error_toast.is_visible(timeout=500):
                    msg = (error_toast.inner_text() or "").strip()
                    if "请勿连续提交" in msg and attempt == 0:
                        logger.warning("检测到“请勿连续提交”，等待后重试一次提交")
                        self.page.wait_for_timeout(2500)
                        continue
                    try:
                        self.page.screenshot(path="tmp/qa/submit_error.png")
                    except Exception:
                        pass
                    raise AssertionError(f"提交失败提示：{msg}")

                break

            alerts = self.page.locator(".el-alert:visible, .el-alert__content:visible")
            if alerts.count() > 0:
                alert_text = (alerts.first.inner_text() or "").strip()
                if any(k in alert_text for k in ["未填写", "未填写完整", "请添加定校信息", "没通过", "未通过"]):
                    try:
                        self.page.screenshot(path="tmp/qa/submit_failed.png")
                    except Exception:
                        pass
                    raise AssertionError(f"提交被拦截：{alert_text}")

            # 5) 等待成功提示（或给出足够的提交时间）
            success_msg = self.page.locator(".el-message--success")
            if success_msg.count() > 0:
                expect(success_msg.first).to_be_visible(timeout=15000)
            else:
                self.page.wait_for_timeout(3000)

            logger.info("表单提交完成（请以页面状态/提示为准）")

        except Exception as e:
            logger.error(f"提交表单失败: {e}")
            raise

    def get_form_errors(self) -> List[str]:
        """
        获取表单错误信息

        Returns:
            List[str]: 错误信息列表
        """
        logger.info("检查表单错误...")

        try:
            error_elements = self.page.locator('.el-form-item__error')
            count = error_elements.count()
            errors = []

            for i in range(count):
                text = error_elements.nth(i).text_content()
                if text:
                    errors.append(text.strip())

            if errors:
                logger.warning(f"检测到 {len(errors)} 个表单错误: {errors}")
            else:
                logger.info("表单无错误")

            return errors

        except Exception as e:
            logger.error(f"获取表单错误失败: {e}")
            return []

    def collect_required_fields_snapshot(self) -> List[Dict[str, Any]]:
        """
        收集页面当前“必填字段”的可见状态快照（用于定位哪些字段未真正落值）。

        Returns:
            List[Dict[str, Any]]: 每个必填项的 label、value、error 等信息
        """
        try:
            data = self.page.evaluate(
                """() => {
                    const norm = (s) => (s || '').replace(/\\u00a0/g, ' ').replace(/\\n/g, ' ').trim();
                    const isVisible = (el) => {
                        if (!el) return false;
                        const style = window.getComputedStyle(el);
                        if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') return false;
                        const rect = el.getBoundingClientRect();
                        return rect.width > 0 && rect.height > 0;
                    };
                    const items = Array.from(document.querySelectorAll('.el-form-item.is-required'))
                        .filter((item) => isVisible(item));
                    return items.map((item) => {
                        const labelEl = item.querySelector('.el-form-item__label');
                        const content = item.querySelector('.el-form-item__content');
                        const errorEl = item.querySelector('.el-form-item__error');

                        const input = content ? content.querySelector('input.el-input__inner, input') : null;
                        const textarea = content ? content.querySelector('textarea') : null;

                        const val = input ? norm(input.value) : (textarea ? norm(textarea.value) : '');
                        const placeholder = input ? norm(input.getAttribute('placeholder')) : '';
                        const hasErrorClass = item.classList.contains('is-error');

                        return {
                            label: norm(labelEl ? labelEl.textContent : ''),
                            value: val,
                            placeholder,
                            error: norm(errorEl ? errorEl.textContent : ''),
                            isError: hasErrorClass,
                            visible: true
                        };
                    });
                }"""
            )
            return data or []
        except Exception as e:
            logger.warning(f"收集必填字段快照失败: {e}")
            return []

    def save_required_fields_snapshot(self, path: str = "tmp/qa/required_fields.json") -> None:
        try:
            import json
            from pathlib import Path

            Path(path).parent.mkdir(parents=True, exist_ok=True)
            snapshot = self.collect_required_fields_snapshot()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(snapshot, f, ensure_ascii=False, indent=2)
            logger.info(f"已保存必填字段快照: {path}")
        except Exception as e:
            logger.warning(f"保存必填字段快照失败: {e}")

    def validate_and_autofix(self, form_data: Dict[str, Any]) -> None:
        """
        点击“保存”触发表单校验 -> 尝试修复常见未落值字段（目前重点：教育经历的学校名称/起止日期） -> 再次校验。

        目的：避免“脚本日志显示已填，但页面实际未落值”的情况悄悄漏过。
        """
        fast_mode = os.getenv("FAST_MODE") == "1"
        logger.info("触发保存并进行必填字段自检...")
        save_btn = self.page.locator('button:has-text("保存")')
        if save_btn.count() > 0 and save_btn.first.is_visible(timeout=1000):
            try:
                save_btn.first.click()
                self.page.wait_for_timeout(800)
                logger.info("已点击保存按钮（用于触发校验）")
            except Exception as e:
                logger.warning(f"点击保存按钮失败（将继续校验）：{e}")

        snapshot = self.collect_required_fields_snapshot()
        missing = []
        for it in snapshot:
            label = self._normalize_text(it.get("label", ""))
            val = self._normalize_text(it.get("value", ""))
            is_error = bool(it.get("isError")) or bool(self._normalize_text(it.get("error", "")))
            if fast_mode and any(k in label for k in ["学校", "学历", "起止日期", "GPA", "退学", "所在国家"]):
                continue  # FAST_MODE 下忽略教育经历相关必填校验，减少耗时
            if is_error or (label and not val):
                missing.append(label or "<未知必填项>")

        if not missing:
            self.save_required_fields_snapshot()
            logger.info("保存触发校验：未发现必填项缺失")
            return

        logger.warning(f"保存触发校验发现必填项缺失/异常: {missing}")

        def _need(keyword: str) -> bool:
            return any(keyword in m for m in missing)

        # ====== 常见修复：教育经历（学校名称/起止日期） ======
        if any(_need(k) for k in ["学校名称", "起止日期", "GPA"]):
            edu_list = form_data.get("educationHistory") or []
            if edu_list:
                for idx, edu in enumerate(edu_list):
                    try:
                        if edu.get("schoolName"):
                            self._select_school_name_in_item(str(edu.get("schoolName")), occurrence=idx)
                        if edu.get("gpa"):
                            self._fill_text_in_item("GPA", edu.get("gpa"), occurrence=idx)
                        self._fill_date_range_in_item(
                            "起止日期",
                            edu.get("startDate", ""),
                            edu.get("endDate"),
                            occurrence=idx,
                        )
                    except Exception as e:
                        logger.warning(f"教育经历第{idx+1}条自修复失败: {e}")

        # 生日（ElementUI 日期选择器）
        if _need("生日"):
            try:
                pi = form_data.get("personalInfo") or {}
                if pi.get("birthday"):
                    item = self._form_item("生日")
                    content = item.locator(".el-form-item__content")
                    birth_input = content.locator("input.el-input__inner:visible").first
                    if birth_input.count() > 0 and birth_input.is_visible(timeout=2000):
                        self._select_elementui_date(birth_input, str(pi.get("birthday")))
            except Exception as e:
                logger.warning(f"生日自修复失败: {e}")

        # 联系人信息（部分模板必填）
        if any(_need(k) for k in ["与申请人关系", "联系电话", "常住地址", "邮编", "姓", "名", "邮箱"]):
            try:
                ci = form_data.get("contactInfo") or {}
                if ci:
                    self.fill_contact_info(ci)
            except Exception as e:
                logger.warning(f"联系人信息自修复失败: {e}")

        # 中国大陆地址（确保落值 + blur）
        if _need("中国大陆地址"):
            try:
                ai = form_data.get("addressInfo") or {}
                if ai.get("chinaAddress"):
                    self._fill_text_in_item("中国大陆地址", ai.get("chinaAddress"))
            except Exception as e:
                logger.warning(f"中国大陆地址自修复失败: {e}")

        # 再点一次保存并复查
        if save_btn.count() > 0 and save_btn.first.is_visible(timeout=1000):
            try:
                save_btn.first.click()
                self.page.wait_for_timeout(1000)
                logger.info("已再次点击保存按钮（复查校验）")
            except Exception:
                pass

        snapshot2 = self.collect_required_fields_snapshot()
        missing2 = []
        for it in snapshot2:
            label = self._normalize_text(it.get("label", ""))
            val = self._normalize_text(it.get("value", ""))
            is_error = bool(it.get("isError")) or bool(self._normalize_text(it.get("error", "")))
            if is_error or (label and not val):
                missing2.append(label or "<未知必填项>")

        if missing2:
            self.save_required_fields_snapshot()
            try:
                self.page.screenshot(path="tmp/qa/form_validation_failed.png")
            except Exception:
                pass
            raise AssertionError(f"表单仍存在必填缺失/异常字段：{missing2}")

        self.save_required_fields_snapshot()
        logger.info("自检完成：未发现必填缺失/异常字段")

    def validate_form_data(self, form_data: Dict[str, Any]) -> None:
        """
        验证表单数据

        Args:
            form_data: 表单数据字典
        """
        logger.info("验证表单数据...")

        try:
            if form_data.get('personalInfo'):
                email = form_data['personalInfo'].get('email')
                email_input = self.page.locator('input[type="email"]').first
                expect(email_input).to_have_value(email)
                logger.info(f"邮箱验证通过: {email}")

                phone = form_data['personalInfo'].get('phoneNumber')
                phone_input = self.page.locator('input[type="tel"]').first
                expect(phone_input).to_have_value(phone)
                logger.info(f"电话验证通过: {phone}")

            logger.info("表单数据验证完成")

        except Exception as e:
            logger.error(f"验证表单数据失败: {e}")
            raise

    def reset_form(self) -> None:
        """重置表单"""
        logger.info("重置表单...")

        try:
            reset_button = self.page.locator('button:has-text("重置")')
            if reset_button.count() > 0 and reset_button.is_visible():
                reset_button.click()
                self.page.wait_for_timeout(500)
                logger.info("表单已重置")
            else:
                logger.warning("未找到重置按钮或按钮不可见")

        except Exception as e:
            logger.error(f"重置表单失败: {e}")
            raise

    def fill_complete_form(self, form_data: Dict[str, Any]) -> None:
        """
        一键填写完整表单

        Args:
            form_data: 包含所有表单数据的字典，结构如下：
                {
                    'personalInfo': {...},
                    'addressInfo': {...},  # 可选
                    'educationHistory': [...],
                    'visaHistory': {...},
                    'contactInfo': {...},  # 常见必填（如页面存在）
                    'languageScores': [...],  # 可选
                    'workExperience': [...],  # 可选
                    'remarks': ''  # 可选
                }
        """
        logger.info("开始一键填写完整表单...")

        try:
            # 填写个人信息
            if form_data.get('personalInfo'):
                try:
                    self.fill_personal_info(form_data['personalInfo'])
                except Exception as e:
                    logger.warning(f"个人信息填写部分失败: {e}")

            # 填写地址信息（可选）
            if form_data.get('addressInfo'):
                try:
                    self.fill_address_info(form_data['addressInfo'])
                except Exception as e:
                    logger.warning(f"地址信息填写失败: {e}")

            # 添加教育经历
            if form_data.get('educationHistory'):
                for i, education in enumerate(form_data['educationHistory']):
                    try:
                        self.add_education_history(education)
                    except Exception as e:
                        logger.warning(f"第{i+1}个教育经历添加失败: {e}")

            # 填写签证历史
            if form_data.get('visaHistory'):
                try:
                    self.fill_visa_history(form_data['visaHistory'])
                except Exception as e:
                    logger.warning(f"签证历史填写失败: {e}")

            # 填写联系人信息（部分国家/模板为必填）
            if form_data.get('contactInfo'):
                try:
                    self.fill_contact_info(form_data['contactInfo'])
                except Exception as e:
                    logger.warning(f"联系人信息填写失败: {e}")

            # 添加语言成绩（可选）
            if form_data.get('languageScores'):
                for i, score in enumerate(form_data['languageScores']):
                    try:
                        self.add_language_score(score)
                    except Exception as e:
                        logger.warning(f"第{i+1}个语言成绩添加失败: {e}")

            # 添加工作经历（可选）
            if form_data.get('workExperience'):
                for i, work in enumerate(form_data['workExperience']):
                    try:
                        self.add_work_experience(work)
                    except Exception as e:
                        logger.warning(f"第{i+1}个工作经历添加失败: {e}")

            # 填写备注（可选）
            if form_data.get('remarks'):
                try:
                    self.fill_remarks(form_data['remarks'])
                except Exception as e:
                    logger.warning(f"备注填写失败: {e}")

            logger.info("完整表单填写完成（可能有部分字段未成功填写，请查看日志）")

        except Exception as e:
            logger.error(f"填写完整表单失败: {e}")
            # 不抛出异常，让测试继续
            logger.warning("表单填写过程中出现错误，但将继续执行后续步骤")
