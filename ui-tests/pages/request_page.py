"""采购申请页 Page Object（对应 frontend/src/views/PurchaseRequests.vue）。"""
import allure
from playwright.sync_api import expect

from pages.base_page import BasePage


class PurchaseRequestPage(BasePage):
    PATH = "/requests"

    def open(self):
        with allure.step("进入采购申请页"):
            self.goto(self.PATH)
            expect(self.page.get_by_role("heading", name="采购申请")).to_be_visible()
        return self

    def create_request(self, reason: str, product_name: str = "办公笔记本电脑", submit: bool = True):
        with allure.step(f"新建采购申请（submit={submit}）：{reason}"):
            self.page.get_by_role("button", name="新建采购申请").click()
            dialog = self.page.locator(".el-dialog").filter(has_text="新建采购申请")
            expect(dialog).to_be_visible()
            self.page.wait_for_load_state("networkidle")

            dialog.get_by_placeholder("请说明采购原因和用途").fill(reason)
            dialog.locator(".el-select").first.click()
            option = self.page.locator(".el-select-dropdown__item").filter(has_text=product_name).first
            expect(option).to_be_visible()
            option.click()

            btn_text = "提交申请" if submit else "保存草稿"
            dialog.get_by_role("button", name=btn_text).click()
            self.expect_toast("采购申请已提交" if submit else "草稿已保存")
            expect(dialog).to_be_hidden()
        return self

    def filter_by_keyword(self, keyword: str):
        with allure.step(f"按关键词筛选：{keyword}"):
            self.page.get_by_placeholder("编号、事由或申请人").fill(keyword)
            self.page.get_by_role("button", name="查询").click()
        return self

    def row_by_reason(self, reason: str):
        return self.page.locator(".el-table__row").filter(has_text=reason).first

    def expect_row_status(self, reason: str, status_text: str):
        row = self.row_by_reason(reason)
        expect(row).to_be_visible()
        expect(row).to_contain_text(status_text)

    def submit_draft_row(self, reason: str):
        with allure.step(f"在列表提交草稿：{reason}"):
            self.row_by_reason(reason).get_by_role("button", name="提交").click()
            self.expect_toast("申请已提交")

    def open_detail(self, reason: str):
        with allure.step(f"打开申请详情：{reason}"):
            self.row_by_reason(reason).get_by_role("button", name="详情").click()
            dialog = self.page.locator(".el-dialog").filter(has_text="采购申请详情")
            expect(dialog).to_be_visible()
            return dialog
