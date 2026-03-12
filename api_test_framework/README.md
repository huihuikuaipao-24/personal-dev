# Enterprise API Automation Test Framework (Cost Center API)

This folder provides a pragmatic enterprise-ready baseline for TÜV SÜD Cost Center API automated testing.

## 你能直接理解的测试方式

为了贴合你们的说法，我们把测试分成两类：

- **模拟测试（不连真实网关）**
  - 对应 pytest 文件：`test_contract.py`
  - 目标：验证字段、状态码语义、解析逻辑
  - 场景：开发自测 / PR 快速回归

- **联调测试（连接 DEV/QA/PRO 真实环境）**
  - 对应 pytest 文件：`test_live_api.py`
  - 目标：验证真实 API Key、网关可达性、端到端行为
  - 场景：环境联调 / 发布前冒烟

## Covered scope

- Query by `loginID`
- Query by `email`
- Response contract validation (`cost_center`, `accounting_area`)
- Error semantics from API document:
  - 200 + `User not Found`
  - 401 invalid authentication
  - 500 technical error (covered via extensible test pattern)
- Environment switching: **DEV/QA/PRO** base URI
- API-Key authentication header

## Quick start

1. Install dependencies:

```bash
pip install -r requirements-test.txt
```

2. Prepare environment variables:

```bash
cp api_test_framework/.env.example api_test_framework/.env
# then edit api_test_framework/.env
```

3. Run 模拟测试（不连真实接口）:

```bash
pytest api_test_framework/tests/test_contract.py
```

4. Run 联调测试（需要 API key 和环境）:

```bash
pytest -m live api_test_framework/tests/test_live_api.py
```

## Suggested CI usage

- On every PR: run `test_contract.py`（模拟测试）.
- On scheduled/nightly or secured runner: run live tests（联调测试）with secrets.
- Export junit xml:

```bash
pytest api_test_framework/tests --junitxml=reports/costcenter-junit.xml
```

## Architecture

See detailed architecture: `api_test_framework/ARCHITECTURE.md`.

- Language/runtime: Python + pytest
- HTTP layer: Python `urllib`
- Validation: Pydantic
- Deployment automation: GitHub Actions by default, Azure DevOps template included.

## CI/CD automation

### GitHub Actions

Workflow file: `.github/workflows/costcenter-api-tests.yml`

- PR / Push: contract tests（模拟测试）
- Manual dispatch (`run_live=true`): live tests（联调测试）with secrets

### Azure DevOps

Template file: `api_test_framework/ci/azure-pipelines.yml`

- Stage `Contract`: always run
- Stage `Live`: run when variable `RunLive=true`
