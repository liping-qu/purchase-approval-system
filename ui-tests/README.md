# Web UI 自动化测试（Playwright + Page Object）

基于 **Python + Playwright + pytest + Page Object 模式** 编写的端到端前端自动化测试，覆盖登录校验、路由守卫、采购申请草稿/提交/筛选、跨角色审批流转与审批留痕回显。

## 目录结构

```text
ui-tests/
├── pages/
│   ├── base_page.py       # 导航与 Element Plus 消息提示封装
│   ├── login_page.py      # 登录页 Page Object
│   ├── request_page.py    # 采购申请页 Page Object
│   └── approval_page.py   # 审批中心页 Page Object
├── tests/
│   ├── test_login_ui.py
│   └── test_procurement_e2e_ui.py
├── conftest.py            # 独立 BrowserContext、失败自动截图与 Trace 留存
├── pytest.ini
└── requirements.txt
```

## 快速运行

先启动被测系统前后端（默认前端地址 `http://localhost:8081`），再执行：

```bash
cd ui-tests
pip install -r requirements.txt
playwright install chromium

# 无头模式运行全部 UI 用例
pytest

# 指定前端地址并展示浏览器界面
UI_BASE_URL=http://localhost:5173 pytest --headed
```

用例失败时会自动在 `ui-tests/reports/artifacts/` 下保存全页截图与 `*-trace.zip`（可用 `playwright show-trace <zip>` 回放每一步操作与网络请求），并同步挂入 Allure 报告。
