"""登录页 UI 自动化用例。"""
import re

import allure
import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage


@allure.epic("采购审批系统 UI")
@allure.feature("登录模块")
@pytest.mark.login
class TestLoginUI:

    @allure.story("正确账号登录成功并跳转工作台")
    @pytest.mark.smoke
    def test_login_success(self, tracked_page):
        login = LoginPage(tracked_page).open()
        login.login("employee", "admin123")
        login.expect_logged_in()

    @allure.story("演示账号一键填入可正常登录")
    def test_fill_demo_account_login(self, tracked_page):
        login = LoginPage(tracked_page).open()
        login.fill_demo_and_submit()
        login.expect_logged_in()

    @allure.story("错误密码弹出错误提示且停留在登录页")
    def test_login_wrong_password_shows_error(self, tracked_page):
        login = LoginPage(tracked_page).open()
        login.login("employee", "wrong-password")
        login.expect_toast("用户名或密码错误")
        expect(tracked_page).to_have_url(re.compile(r".*/login"))

    @allure.story("空用户名提交触发前端表单校验")
    def test_login_empty_form_validation(self, tracked_page):
        login = LoginPage(tracked_page).open()
        tracked_page.locator("button.login-button").click()
        login.expect_validation_error("请输入用户名")

    @allure.story("未登录直接访问受保护路由自动重定向到登录页")
    def test_unauthenticated_redirect_to_login(self, tracked_page):
        tracked_page.goto("/requests")
        expect(tracked_page).to_have_url(re.compile(r".*/login\?redirect=%2Frequests"))
