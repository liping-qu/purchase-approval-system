"""审批中心页 Page Object（对应 frontend/src/views/Approvals.vue）。"""
import allure
from playwright.sync_api import expect

from pages.base_page import BasePage


class ApprovalPage(BasePage):
    PATH = "/approvals"

    def open(self):
        with allure.step("进入审批中心"):
            self.goto(self.PATH)
            expect(self.page.get_by_role("heading", name="审批中心")).to_be_visible()
        return self

    def search(self, keyword: str):
        self.page.get_by_placeholder("申请编号、事由或申请人").fill(keyword)
        self.page.get_by_role("button", name="查询").click()
        return self

    def approve_row(self, reason: str, comment: str = "同意采购"):
        with allure.step(f"审批通过：{reason}"):
            row = self.page.locator(".el-table__row").filter(has_text=reason).first
            expect(row).to_be_visible()
            row.get_by_role("button", name="通过").click()

            dialog = self.page.locator(".el-dialog").filter(has_text="通过采购申请")
            expect(dialog).to_be_visible()
            dialog.get_by_placeholder("审批意见（选填）").fill(comment)
            dialog.get_by_role("button", name="确认通过").click()
            self.expect_toast("申请已通过")
            expect(dialog).to_be_hidden()

    def reject_row(self, reason: str, comment: str = "预算超支"):
        with allure.step(f"审批驳回：{reason}"):
            row = self.page.locator(".el-table__row").filter(has_text=reason).first
            expect(row).to_be_visible()
            row.get_by_role("button", name="驳回").click()

            dialog = self.page.locator(".el-dialog").filter(has_text="驳回采购申请")
            expect(dialog).to_be_visible()
            dialog.get_by_placeholder("请输入驳回原因").fill(comment)
            dialog.get_by_role("button", name="确认驳回").click()
            self.expect_toast("申请已驳回")
            expect(dialog).to_be_hidden()
