"""Page Object 基类：封装公共导航与 Element Plus 消息提示等待。"""
from playwright.sync_api import Page, expect


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def goto(self, path: str):
        self.page.goto(path, wait_until="networkidle")

    def expect_toast(self, text: str):
        toast = self.page.locator(".el-message").filter(has_text=text).first
        expect(toast).to_be_visible()
