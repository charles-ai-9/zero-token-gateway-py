# Zero Token Gateway (Python)

零成本 AI 访问网关 —— 无需 API Token，通过浏览器 Web 凭证免费调用 DeepSeek、Claude、豆包等 AI 模型。

## 目录结构

```
zero-token-gateway-py/
├── config/                  # 全局配置与数据模型
│   ├── models.py            # Pydantic 数据模型（请求/响应/凭证）
│   ├── settings.py          # 环境变量配置（pydantic-settings）
│   └── __init__.py
├── auth/                    # 凭证持久化
│   ├── store.py             # 读写 .state/credentials/{provider}.json
│   └── __init__.py
├── browser/                 # 浏览器自动化
│   ├── chrome.py            # Playwright Chrome 管理（有头启动 / CDP 连接）
│   └── __init__.py
├── providers/               # 各平台认证 + 客户端（可扩展）
│   ├── deepseek/
│   │   ├── auth.py          # 有头 Chrome 登录，捕获 Bearer + Cookie
│   │   ├── client.py        # 携带凭证直连 DeepSeek Web API
│   │   └── __init__.py
│   ├── claude/
│   │   ├── auth.py          # CDP 连接已登录 Chrome，提取 Cookie
│   │   ├── client.py        # 在浏览器上下文中 fetch，绕过 Cloudflare
│   │   └── __init__.py
│   ├── doubao/
│   │   ├── auth.py          # 手动粘贴 sessionid
│   │   ├── client.py        # 转发到本地 doubao-free-api 代理
│   │   └── __init__.py
│   └── __init__.py
├── stream/                  # SSE 流解析（各平台 → OpenAI 兼容格式）
│   ├── deepseek_parser.py
│   ├── claude_parser.py
│   ├── doubao_parser.py     # 透传（代理已兼容 OpenAI 格式）
│   └── __init__.py
├── gateway/                 # 本地 API 网关（FastAPI）
│   ├── app.py               # FastAPI 路由（/health /v1/models /v1/chat/completions）
│   ├── router.py            # Provider 路由分发（按 model 前缀）
│   └── __init__.py
├── cli/                     # 命令行工具（Typer + Rich）
│   ├── main.py              # auth / start / status 命令
│   └── __init__.py
├── tests/
│   ├── test_providers/      # Provider 客户端单元测试
│   ├── test_gateway/        # FastAPI 端点测试
│   └── test_stream/         # SSE 解析器测试
├── scripts/
│   ├── setup.sh             # 一键安装环境
│   └── start-chrome-debug.sh # 启动 Claude 专用 Chrome 调试实例
├── .state/                  # 运行时凭证（已 gitignore）
├── .env.example             # 环境变量模板
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## 快速开始

### 1. 安装

```bash
cd zero-token-gateway-py
bash scripts/setup.sh
source .venv/bin/activate
```

### 2. 认证

**DeepSeek**（自动弹出浏览器登录）：
```bash
python -m cli.main auth --provider deepseek
```

**Claude**（需先启动调试 Chrome）：
```bash
bash scripts/start-chrome-debug.sh   # 在弹出的 Chrome 中登录 claude.ai
python -m cli.main auth --provider claude
```

**豆包**（手动复制 sessionid）：
```bash
python -m cli.main auth --provider doubao
```

### 3. 启动网关

```bash
python -m cli.main start
# Gateway running at http://127.0.0.1:3001
```

### 4. 调用

```bash
curl http://127.0.0.1:3001/v1/chat/completions \
  -H "Authorization: Bearer change-me-please" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek-chat",
    "messages": [{"role": "user", "content": "你好"}],
    "stream": true
  }'
```

## 支持的模型

| 前缀 | Provider | 示例 model |
|------|----------|-----------|
| `deepseek-*` | DeepSeek Web | `deepseek-chat`, `deepseek-reasoner` |
| `claude-*` | Claude Web (CDP) | `claude-3-5-sonnet-20241022` |
| `doubao-*` | 豆包代理 | `doubao-pro-4k` |

## 查看凭证状态

```bash
python -m cli.main status
```

## 运行测试

```bash
pytest
```

## 扩展新平台

1. 新建 `providers/{platform}/auth.py` — 浏览器登录 + 凭证捕获
2. 新建 `providers/{platform}/client.py` — 调用平台 Web API，返回 `AsyncIterator[bytes]`
3. 新建 `stream/{platform}_parser.py` — 将原始 SSE 转换为 OpenAI 格式
4. 在 `gateway/router.py` 的 `_detect_provider()` 和 `dispatch()` 中注册新 Provider
5. 在 `cli/main.py` 的 `auth` 命令中添加分支

## 安全说明

- `.state/credentials/` 存放明文 Cookie/Bearer，已加入 `.gitignore`，**切勿提交**
- 网关仅监听 `127.0.0.1`，不对外暴露
- 修改 `.env` 中的 `GATEWAY_TOKEN` 为强随机值
- Web Session 有效期有限，过期后重新运行 `auth` 命令刷新

