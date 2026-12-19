"""核心前端业务链路 UI 自动化：员工提申请 → 列表筛选 → 负责人审批 → 详情回显审批留痕。"""
import uuid

import allure
import pytest
from playwright.sync_api import expect

from pages.approval_page import ApprovalPage
from pages.login_page import LoginPage
from pages.request_page import PurchaseRequestPage


@allure.epic("采购审批系统 UI")
@allure.feature("采购申请与审批主流程")
@pytest.mark.e2e
class TestProcurementFlowUI:

    @allure.story("保存草稿 → 在列表提交 → 列表状态变为待审批")
    def test_create_draft_and_submit(self, tracked_page):
        reason = f"UI草稿提交-{uuid.uuid4().hex[:6]}"
        LoginPage(tracked_page).open().login("employee", "admin123").expect_logged_in()

        req_page = PurchaseRequestPage(tracked_page).open()
        req_page.create_request(reason, submit=False)
        req_page.filter_by_keyword(reason)
        req_page.expect_row_status(reason, "草稿")

        req_page.submit_draft_row(reason)
        req_page.expect_row_status(reason, "待审批")

    @allure.story("员工提交申请 → 部门负责人审批通过 → 员工详情页可见审批留痕")
    @pytest.mark.smoke
    def test_submit_and_approve_e2e(self, browser, ui_base_url, tracked_page):
        reason = f"UI全流程-{uuid.uuid4().hex[:6]}"
        comment = "UI自动化审批通过"

        with allure.step("1. 员工登录并新建提交采购申请"):
            LoginPage(tracked_page).open().login("employee", "admin123").expect_logged_in()
            req_page = PurchaseRequestPage(tracked_page).open()
            req_page.create_request(reason, submit=True)
            req_page.filter_by_keyword(reason)
            req_page.expect_row_status(reason, "待审批")

        with allure.step("2. 部门负责人在独立会话审批通过"):
            mgr_ctx = browser.new_context(viewport={"width": 1440, "height": 900}, base_url=ui_base_url)
            mgr_page = mgr_ctx.new_page()
            try:
                LoginPage(mgr_page).open().login("manager", "admin123").expect_logged_in()
                ApprovalPage(mgr_page).open().search(reason).approve_row(reason, comment=comment)
            finally:
                mgr_ctx.close()

        with allure.step("3. 员工刷新列表验证状态变更为已通过，详情弹窗展示审批留痕"):
            req_page.filter_by_keyword(reason)
            req_page.expect_row_status(reason, "已通过")
            detail = req_page.open_detail(reason)
            expect(detail).to_contain_text(comment)

    @allure.story("普通员工无审批权限访问审批中心提示警告")
    def test_employee_access_approvals_denied_message(self, tracked_page):
        LoginPage(tracked_page).open().login("employee", "admin123").expect_logged_in()
        ap = ApprovalPage(tracked_page).open()
        ap.expect_toast("当前账号没有审批权限")
