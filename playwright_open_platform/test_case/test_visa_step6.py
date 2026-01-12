import json
import logging
import os
import re
import time
from pathlib import Path

from playwright.sync_api import expect

from common.VisaMaterialsUploadHelper import VisaMaterialsUploadHelper

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def _pick_student_from_step6_list(page, country: str) -> str:
    """
    从“提交签证资料”列表中挑选一个学生（优先匹配国家）。
    """
    url = "https://test-open.xiaoxiedu.com/service/master/manage?status=175"
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_load_state("networkidle")

    # 等待表格数据渲染（该页数据为接口异步加载，networkidle 不一定等到渲染完成）
    rows_locator = page.locator(".el-table__body-wrapper tbody tr")
    try:
        expect(rows_locator.first).to_be_visible(timeout=15000)
    except Exception:
        # fallback：只要页面上出现 XT 学号即可
        expect(page.locator("text=/XT\\d{6,}/").first).to_be_visible(timeout=15000)

    rows = rows_locator
    if rows.count() == 0:
        rows = page.locator("tr").filter(has_text=re.compile(r"XT\d+"))

    target = None
    for i in range(min(rows.count(), 30)):
        row = rows.nth(i)
        try:
            txt = row.inner_text(timeout=2000)
        except Exception:
            continue
        if not re.search(r"XT\d+", txt):
            continue
        if country and country in txt:
            target = txt
            break
        if target is None:
            target = txt

    if not target:
        page.screenshot(path="tmp/qa/step6_list_empty.png", full_page=True)
        raise AssertionError("未在第6步列表中找到可用学生（status=175）")

    m = re.search(r"(XT\d+)", target)
    if not m:
        raise AssertionError(f"无法从列表行提取学生ID: {target}")
    return m.group(1)


def test_upload_visa_attachments_by_country(browser_page):
    """
    第6步：提交/补交签证资料
    - 入参：国家（VISA_COUNTRY），默认“英国”
    - 入参：学生ID（VISA_STUDENT_ID），不传则自动从列表挑选
    """
    country = (os.getenv("VISA_COUNTRY") or "英国").strip()
    student_id = (os.getenv("VISA_STUDENT_ID") or "").strip()
    if not student_id:
        student_id = _pick_student_from_step6_list(browser_page, country)
    logger.info(f"Step6 将为学生上传签证附件: student_id={student_id}, country={country}")

    helper = VisaMaterialsUploadHelper(browser_page)
    helper.navigate_to_step6(student_id)
    helper.select_country_tab(country)

    files = helper.build_country_files(country)
    Path("tmp/qa").mkdir(parents=True, exist_ok=True)
    evidence = {
        "studentId": student_id,
        "country": country,
        "files": [str(p) for p in files],
        "ts": int(time.time()),
    }
    with open("tmp/qa/step6_upload_plan.json", "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=2)

    helper.upload_visa_attachments(country, files)

    # 证据：至少出现一个文件名（通常在“补交记录/附件”区域）
    expect(browser_page.get_by_text(files[0].name).first).to_be_visible(timeout=20000)
    browser_page.screenshot(path="tmp/qa/after_step6_upload.png", full_page=True)
