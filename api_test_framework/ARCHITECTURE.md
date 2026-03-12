# Cost Center API 自动化测试架构

## 1) 技术栈与语言

- 语言：Python 3.12
- 测试框架：pytest
- 契约校验：Pydantic v2
- HTTP 调用：Python 标准库 `urllib`（避免额外三方依赖，适合受限网络环境）
- 配置管理：`python-dotenv` + `PyYAML`

## 2) 用你们术语解释测试分层

- **模拟测试**（原先叫离线）
  - 不访问真实 DEV/QA/PRO 网关
  - 通过 mock/monkeypatch 验证接口契约与错误语义
  - 运行快、稳定，适合 PR 必跑

- **联调测试**（原先叫在线）
  - 访问真实 DEV/QA/PRO
  - 验证 API Key、网络连通、真实返回
  - 适合发布前、定时任务、受保护分支

## 3) 目录分层架构

```text
api_test_framework/
├─ config/
│  └─ environments.yaml     # DEV/QA/PRO 基础地址
├─ src/
│  ├─ settings.py           # 环境与密钥加载
│  ├─ client.py             # API 客户端（鉴权 + 请求封装）
│  └─ models.py             # 响应契约模型
└─ tests/
   ├─ test_contract.py      # 模拟测试
   └─ test_live_api.py      # 联调测试
```

- `settings.py`：将 `env + yaml` 组合为统一运行时配置。
- `client.py`：提供 `get_by_login_id` 和 `get_by_email` 两种标准查询。
- `models.py`：对 `cost_center` / `accounting_area` 做强约束。

## 4) 环境策略（DEV / QA / PRO）

- `COSTCENTER_ENV=dev|qa|pro`
- 默认环境：`dev`
- 如果某环境地址暂未确定，可通过 `COSTCENTER_BASE_URL` 临时覆盖。

## 5) CI/CD 部署建议

### GitHub Actions（默认推荐）

- `contract-tests`：每次 push / PR 自动执行（模拟测试）。
- `live-tests`：手动触发（workflow_dispatch），并要求提供 `COSTCENTER_API_KEY` 等 secrets（联调测试）。

### Azure DevOps（可选）

- PR Pipeline 仅执行模拟测试。
- Stage `Live` 通过变量 `RunLive=true` 决定是否执行联调测试。
- 使用 Variable Group 或 Key Vault 注入 `COSTCENTER_API_KEY`。

## 6) 密钥与合规

- 不在仓库提交真实 API Key。
- `.env.example` 仅保留占位符。
- CI 中通过 Secrets/Key Vault 注入运行时参数。
