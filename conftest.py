import time
import logging
import os

import pytest

from common.read_config import read_yaml_file

import pytest
from playwright.sync_api import sync_playwright, expect
from urllib.parse import urljoin

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@pytest.fixture(scope="session", autouse=False)
def browser_page():
    # 读取配置
    read_config = read_yaml_file()
    chrome = read_config["browser"]['chrome']

    # 支持通过环境变量切换环境 (TEST/UAT)
    env = os.getenv("ENV", "testing").lower()
    if env not in ["testing", "uat"]:
        logger.warning(f"未知环境: {env}，使用默认环境: testing")
        env = "testing"

    logger.info(f"当前运行环境: {env.upper()}")
    testing = read_config['open_platform'][env]
    login_user = testing.get("login_user") or testing.get("test_user") or testing.get("admin")
    if not login_user:
        raise ValueError(f"配置文件缺少登录账号信息：open_platform.{env}.login_user/test_user/admin")

    def _env_bool(name: str):
        v = os.getenv(name)
        if v is None:
            return None
        v = v.strip().lower()
        if v in {"1", "true", "yes", "y", "on"}:
            return True
        if v in {"0", "false", "no", "n", "off"}:
            return False
        return None

    with sync_playwright() as p:
        # 三步发生在这里
        # ① 启动浏览器进程（chromium/firefox/webkit）
        # ② 把异步事件循环悄悄跑在后台线程，让你用同步语法
        # ③ 代码块结束后，自动关掉浏览器、清掉临时文件
        try:
            # 启动浏览器进程,headless=False
            headless_override = _env_bool("HEADLESS")
            headless_value = headless_override if headless_override is not None else chrome["headless"]
            logger.info(f"headless的值是：{headless_value}")
            browser = p.chromium.launch(
                headless=headless_value,
                args=["--start-maximized"]  # 启动时最大化窗口（Chromium 特有）
            )
        except KeyError as e:
            raise ValueError(f"配置文件缺少必要字段: {e}")
        except Exception as e:
            raise RuntimeError(f"启动浏览器失败: {e}")

        # 关键：viewport=None → 放弃 Playwright 对 viewport 的控制
        context = browser.new_context(
            viewport=None  # 必须设为 None！否则会被强制缩放
        )

        page = context.new_page()


        # 打开后台登录页面
        admin_url = urljoin(testing['url'], "/xiaoxiadmin")
        timeout_ms = int(chrome.get("timeout", 60)) * 1000
        page.goto(admin_url, wait_until="domcontentloaded", timeout=timeout_ms)
        page.wait_for_selector('input[placeholder="账号"]', timeout=timeout_ms)
        page.wait_for_timeout(500)                              # 等待500毫秒
        # 填写登录表单
        page.fill('input[placeholder="账号"]', login_user['username'])
        page.wait_for_timeout(500)                              # 等待500毫秒
        page.type('input[placeholder="密码"]', text=login_user['password'], delay=100)
        page.click('//*[@id="app"]/div/form/div[3]/div/button')  # 点击登录按钮
        page.wait_for_url("**/index", timeout=int(chrome.get("timeout", 60)) * 1000)


        # 断言登录成功后跳转的网址（支持多环境）
        expected_url = urljoin(testing['url'], "/index")
        assert page.url == expected_url
        expect(page).to_have_url(expected_url)
        # ⚡ 在 yield 之前完成所有操作
        yield page
        delay = 1 if os.getenv("FAST_MODE") == "1" else 5
        logger.info(f"测试结束,{delay}s后关闭资源")
        time.sleep(delay)
        # 测试函数使用完毕后关闭资源
        context.close()
        browser.close()
