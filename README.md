[iHRM接口自动化测试设计文档.md](https://github.com/user-attachments/files/28290668/iHRM.md)
# iHRM 智能人力资源管理系统 接口自动化测试框架设计文档

## 1. 项目概述

### 1.1 项目背景

iHRM（智能人力资源管理系统）是覆盖企业员工全生命周期管理的人力资源平台，核心模块包括登录认证、组织架构管理、员工信息 CRUD、绩效考核等。随着业务迭代频率加快，手工回归测试的效率和覆盖率已无法满足交付需求，需要搭建一套稳定、可维护的接口自动化测试框架来保障核心业务链路的质量。

### 1.2 项目目标

- 覆盖 50+ 核心接口测试用例，涵盖员工全生命周期的关键业务链路
- 搭建可扩展的自动化测试框架，支持用例快速开发和维护
- 接入 CI/CD 流水线，实现每日自动回归，回归效率提升 70%
- 降低核心模块线上缺陷率 40%

### 1.3 测试范围

| 模块 | 测试内容 | 优先级 |
|------|---------|--------|
| 登录认证 | 登录/登出、Token 刷新、权限校验 | P0 |
| 员工管理 | 员工增删改查、批量导入、状态流转 | P0 |
| 组织架构 | 部门增删改查、组织树查询、岗位管理 | P1 |
| 绩效考核 | 考核模板 CRUD、评分提交、结果查询 | P1 |

---

## 2. 技术选型

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 主开发语言 |
| Pytest | 7.x | 测试框架，用例管理和执行 |
| Requests | 2.x | HTTP 请求发送 |
| PyYAML | 6.x | 测试数据与配置管理 |
| pytest-html | 4.x | 生成可视化测试报告 |
| Jenkins | 2.x | CI/CD 流水线调度 |
| Git | — | 版本控制 |

---

## 3. 系统架构设计

### 3.1 整体架构

```
┌──────────────────────────────────────────────┐
│                  CI/CD (Jenkins)              │
│          每日构建 / 手动触发 / 报告分发         │
└──────────────────┬───────────────────────────┘
                   │ 调度触发
                   ▼
┌──────────────────────────────────────────────┐
│              测试框架 (Pytest)                │
│  ┌──────────┬──────────┬──────────┬───────┐  │
│  │ 用例层    │ 业务层    │ 工具层    │ 配置层 │  │
│  │tests/    │services/ │utils/    │config/ │  │
│  └──────────┴──────────┴──────────┴───────┘  │
└──────────────────┬───────────────────────────┘
                   │ HTTP (Requests)
                   ▼
┌──────────────────────────────────────────────┐
│           iHRM 接口服务 (RESTful API)         │
└──────────────────────────────────────────────┘
```

### 3.2 项目目录结构

```
ihrm-api-test/
├── config/                     # 配置层
│   ├── settings.yaml           # 环境配置（URL、数据库连接等）
│   └── global_config.py        # 配置加载与全局常量
├── data/                       # 测试数据
│   ├── login_data.yaml         # 登录用例数据
│   ├── employee_data.yaml      # 员工用例数据
│   └── templates/              # 请求模板
├── services/                   # 业务封装层
│   ├── login_service.py        # 登录相关 API 封装
│   ├── employee_service.py     # 员工管理 API 封装
│   ├── org_service.py          # 组织架构 API 封装
│   └── performance_service.py  # 绩效考核 API 封装
├── utils/                      # 工具层
│   ├── request_client.py       # 请求客户端（鉴权、重试、日志）
│   ├── logger.py               # 日志模块
│   ├── assert_utils.py         # 断言校验扩展
│   └── data_helper.py          # 测试数据生成
├── tests/                      # 用例层
│   ├── conftest.py             # 全局 fixture（登录鉴权、前置数据）
│   ├── test_login.py           # 登录模块用例
│   ├── test_employee.py        # 员工管理用例
│   ├── test_organization.py    # 组织架构用例
│   └── test_performance.py     # 绩效考核用例
├── reports/                    # 测试报告输出
├── requirements.txt
├── pytest.ini                  # Pytest 配置
└── run.py                      # 执行入口
```

---

## 4. 核心模块设计

### 4.1 配置管理模块

采用 YAML 格式管理多环境配置，支持开发、测试、预发布环境一键切换。

```yaml
# config/settings.yaml
env: test

test:
  base_url: "https://test-api.ihrm.com"
  database:
    host: "test-db.ihrm.com"
    port: 3306

staging:
  base_url: "https://staging-api.ihrm.com"
```

通过 `global_config.py` 在框架启动时加载对应环境的配置，注入到全局作用域，避免用例中硬编码 URL 和连接信息。

### 4.2 请求客户端

封装 `requests.Session`，提供统一的 HTTP 请求入口：

- **鉴权注入**：自动从 fixture 获取 Token 并注入请求头 `Authorization: Bearer <token>`
- **日志记录**：每次请求自动记录 URL、Method、Request Body 和 Response，便于失败溯源
- **重试机制**：对 5xx 错误和网络超时自动重试，默认重试 2 次
- **超时控制**：统一设置连接超时和读取超时，避免用例因服务无响应而挂死

### 4.3 业务服务层

将每个模块的 API 封装为独立的 Service 类，对外提供清晰的业务方法：

```python
class EmployeeService:
    def __init__(self, client):
        self.client = client

    def create_employee(self, payload: dict) -> dict:
        return self.client.post("/api/v1/employees", json=payload)

    def get_employee(self, emp_id: str) -> dict:
        return self.client.get(f"/api/v1/employees/{emp_id}")

    def update_employee(self, emp_id: str, payload: dict) -> dict:
        return self.client.put(f"/api/v1/employees/{emp_id}", json=payload)

    def delete_employee(self, emp_id: str) -> dict:
        return self.client.delete(f"/api/v1/employees/{emp_id}")
```

业务层隔离了接口细节，用例层只需关注业务逻辑和断言，实现良好的分层解耦。

### 4.4 日志与报告模块

- **日志模块**：基于 Python `logging` 模块定制，支持控制台输出和文件持久化，按日期滚动归档。日志格式包含时间戳、模块名、日志级别、具体内容。
- **测试报告**：通过 `pytest-html` 插件在用例执行结束后自动生成 HTML 报告，包含用例通过率、执行时长、失败截图（如有）和完整的请求/响应记录。

### 4.5 动态前置处理机制 (Pytest Fixture)

利用 Pytest 的 fixture 机制实现测试前置依赖的自动注入，核心设计：

- **Session 级登录 fixture**：整个测试会话仅登录一次，Token 缓存复用，避免重复登录开销
- **Function 级数据 fixture**：每个用例执行前自动准备所需的测试数据（如创建临时部门、添加测试员工），用例结束后通过 teardown 自动清理
- **参数化 fixture**：通过 `pytest.mark.parametrize` 与 YAML 数据文件联动，同一用例携带多组数据执行，覆盖正常和异常场景

```python
# conftest.py
@pytest.fixture(scope="session")
def auth_token(client):
    """全局鉴权 fixture，整个会话只执行一次"""
    login_data = {"username": "admin", "password": "123456"}
    resp = client.post("/api/v1/login", json=login_data)
    return resp.json()["token"]

@pytest.fixture
def test_employee(auth_token, client):
    """用例级 fixture：创建测试员工，用例结束后清理"""
    resp = client.post("/api/v1/employees", json={...})
    emp_id = resp.json()["id"]
    yield emp_id
    # teardown: 清理测试数据
    client.delete(f"/api/v1/employees/{emp_id}")
```

---

## 5. 测试用例设计

### 5.1 用例设计原则

- **原子性**：每个用例验证一个明确的测试点，避免用例间耦合
- **多场景覆盖**：每个接口覆盖正常路径、边界值、参数异常、权限校验四类场景
- **数据驱动**：用例逻辑与测试数据分离，通过 YAML 文件管理数据集
- **可追溯**：用例命名遵循 `test_<模块>_<场景>_<期望结果>` 规范

### 5.2 用例示例

**登录模块用例设计：**

| 用例ID | 用例名称 | 输入 | 预期结果 |
|--------|---------|------|---------|
| TC-LOG-001 | test_login_success | 正确用户名密码 | 200, 返回 Token |
| TC-LOG-002 | test_login_wrong_password | 正确用户名 + 错误密码 | 401, 密码错误提示 |
| TC-LOG-003 | test_login_empty_username | 空用户名 | 400, 参数校验失败 |
| TC-LOG-004 | test_login_expired_token | 已过期 Token | 401, Token 过期提示 |

**员工管理模块用例设计（以创建员工为例）：**

```python
# tests/test_employee.py
@pytest.mark.parametrize("payload,expected_code", [
    ({"name": "张三", "dept_id": 1, "position": "工程师"}, 201),
    ({"name": "", "dept_id": 1, "position": "工程师"}, 400),
    ({"name": "张三", "dept_id": 99999, "position": "工程师"}, 404),
])
def test_create_employee(payload, expected_code, auth_token, client):
    resp = client.post("/api/v1/employees", json=payload)
    assert resp.status_code == expected_code
    if expected_code == 201:
        assert resp.json()["id"] is not None
```

### 5.3 测试数据管理

采用 YAML 数据驱动，测试数据与用例逻辑分离：

```yaml
# data/employee_data.yaml
create_cases:
  - name: "正常创建-包含所有必填字段"
    payload: { "name": "测试员工", "dept_id": 1, "position": "工程师" }
    expect_code: 201

  - name: "异常-姓名为空"
    payload: { "name": "", "dept_id": 1, "position": "工程师" }
    expect_code: 400

  - name: "异常-部门不存在"
    payload: { "name": "测试", "dept_id": 99999, "position": "工程师" }
    expect_code: 404
```

---

## 6. CI/CD 集成设计

### 6.1 Jenkins 流水线

```
┌──────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────┐
│ 代码提交  │───▶│ 拉取最新代码  │───▶│ 执行测试套件  │───▶│ 生成报告  │
│ (Git)    │    │              │    │ (Pytest)     │    │ (HTML)   │
└──────────┘    └──────────────┘    └──────────────┘    └────┬─────┘
                                                            │
                                          ┌─────────────────┘
                                          ▼
                              ┌───────────────────────┐
                              │ 报告归档 + 邮件/IM 通知 │
                              └───────────────────────┘
```

- **触发方式**：每日凌晨 2:00 定时构建 + 代码合并触发
- **执行命令**：`pytest tests/ -v --html=reports/report.html --self-contained-html`
- **报告归档**：HTML 报告归档到 Jenkins 构建产物，同时邮件发送给 QA 团队
- **失败处理**：核心用例（P0）失败时通过企业微信/钉钉发送即时告警

### 6.2 效果指标

| 指标 | 优化前 | 优化后 |
|------|--------|--------|
| 回归执行耗时 | 4 人时/轮 | 0.5 小时/轮（自动） |
| 回归效率 | — | 提升 70% |
| 核心模块线上缺陷率 | — | 下降 40% |

---

## 7. 扩展性设计

框架后续可扩展方向：

- **数据库校验层**：封装 DB 操作工具，用例可直接查询数据库验证数据落库的正确性
- **Mock 服务集成**：对第三方依赖（如短信、邮件服务）接入 Mock，提升测试稳定性
- **性能基线**：在关键接口加入响应时间断言，联动 Jenkins 进行性能回归监控
- **Allure 报告**：替换或补充 pytest-html，生成更丰富的趋势图表和分类报告

---

## 8. 附录

### 8.1 环境依赖

```
requests==2.31.0
pytest==7.4.3
pytest-html==4.1.1
PyYAML==6.0.1
pytest-rerunfailures==13.0
```

### 8.2 Pytest 配置 (pytest.ini)

```ini
[pytest]
addopts = -v -s --html=reports/report.html --self-contained-html
testpaths = tests/
python_files = test_*.py
python_classes = Test*
python_functions = test_*
```
