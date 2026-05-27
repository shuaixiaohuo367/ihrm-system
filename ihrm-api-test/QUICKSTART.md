# iHRM API Test Framework - 快速使用指南

## 项目概述

这个项目是一个完整的接口自动化测试框架，用于 iHRM （智能人力资源管理系统）。框架采用分层架构设计，覆盖登录认证、员工管理、组织架构、绩效考核等模块。

## 快速开始

### 1. 环境准备

系统已自动配置 Python 3.13，请使用 `py -3.13` 命令来执行所有 Python 脚本。

### 2. 运行测试

以下是各种常用的运行方式：

#### 运行所有测试：
```bash
cd "e:\code1\agent one\ihrm-api-test"
py -3.13 run.py
```

#### 只运行 P0 优先级的核心测试：
```bash
py -3.13 run.py -m p0
```

#### 只运行冒烟测试：
```bash
py -3.13 run.py -m smoke
```

#### 运行特定模块的测试：
```bash
py -3.13 -m pytest tests/test_login.py -v
py -3.13 -m pytest tests/test_employee.py -v
```

#### 生成 HTML 测试报告：
```bash
py -3.13 run.py --report
# 报告将生成在 reports/report.html
```

#### 查看帮助信息：
```bash
py -3.13 run.py --help
```

### 3. 配置环境

编辑 `config/settings.yaml` 文件可以配置不同的测试环境：

```yaml
env: test  # 可选值: dev, test, staging

test:
  base_url: "https://test-api.ihrm.com"
  timeout: 30
  retry_times: 2
  # ... 其他配置
```

### 4. 项目结构说明

```
ihrm-api-test/
├── config/          # 配置层
├── data/            # 测试数据
├── services/        # 业务封装层
├── utils/           # 工具层
├── tests/           # 用例层
├── reports/         # 测试报告输出
├── pytest.ini       # Pytest 配置
├── requirements.txt # 依赖清单
└── run.py           # 执行入口
```

### 5. 验证项目

运行 `verify.py` 可以验证核心模块是否正常加载：

```bash
py -3.13 verify.py
```

## 注意事项

- 所有测试用例需要 iHRM 后端服务支持
- 默认使用 admin/admin123 账号登录
- 你可以通过环境变量自定义测试账号
- 框架支持自动重试失败的请求
