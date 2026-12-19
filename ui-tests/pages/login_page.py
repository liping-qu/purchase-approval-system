"""登录页 Page Object（对应 frontend/src/views/Login.vue）。"""
import re

import allure
from playwright.sync_api import expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    def open(self):
        with allure.step("打开登录页"):
            self.goto(self.PATH)
            expect(self.page.get_by_placeholder("请输入用户名")).to_be_visible()
        return self

    def login(self, username: str, password: str):
        with allure.step(f"输入账号 {username} 并提交登录"):
            self.page.get_by_placeholder("请输入用户名").fill(username)
            self.page.get_by_placeholder("请输入密码").fill(password)
            self.page.locator("button.login-button").click()
        return self

    def fill_demo_and_submit(self):
        with allure.step("点击一键填入演示账号并登录"):
            self.page.get_by_role("button", name="一键填入").click()
            self.page.locator("button.login-button").click()
        return self

    def expect_logged_in(self):
        self.expect_toast("登录成功")
        expect(self.page).to_have_url(re.compile(r".*/dashboard"))

    def expect_validation_error(self, message: str):
        expect(self.page.locator(".el-form-item__error").filter(has_text=message)).to_be_visible()
