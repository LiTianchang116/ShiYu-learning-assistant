# 诗语-全能学习助手

一个集成多种 AI 学习工具的 Web 应用，基于 FastAPI + LangChain + MIMO 大模型，前端为纯 HTML/CSS/JavaScript，无需 Node.js。

## 功能

| 功能 | 说明 | 大模型 |
|------|------|--------|
| 通用对话 | 与 AI 助手"诗语"自由聊天 | MIMO |
| 格式修改 | 通过自然语言修改 Word 文档格式（加粗、居中、改字号等） | MIMO (Function Calling) |
| 词频分析 | 英文文档词频统计，支持导出 Excel | 不需要 |
| 思维导图 | 从文本/文档提取知识点生成思维导图 | MIMO |
| 学习路径 | AI 生成个性化学习路径规划 | MIMO |

## 环境要求

- Python 3.10+
- MIMO API Key

## 快速启动

### 1. 配置环境变量

在 `backend/` 目录下创建 `.env` 文件：

```
MIMO_API_KEY=你的MIMO API密钥
```

### 2. 安装依赖并启动

```bash
cd backend
pip install -r requirements.txt
py main.py
```

服务运行在 http://localhost:8000，浏览器自动打开页面。

## 项目结构

```
learning-assistant/
├── backend/
│   ├── main.py              # FastAPI 入口，启动服务
│   ├── config.py            # 配置（API Key、模型、路径等）
│   ├── memory.py            # 对话记忆管理（JSON 文件存储）
│   ├── cleanup.py           # 临时文件定时清理
│   ├── requirements.txt     # Python 依赖
│   ├── static/
│   │   └── index.html       # 前端页面（纯 HTML/CSS/JS）
│   ├── routes/              # API 路由
│   │   ├── chat_routes.py   # 通用对话
│   │   ├── format_routes.py # 文档格式修改
│   │   ├── wordfreq_routes.py
│   │   ├── mindmap_routes.py
│   │   └── learning_routes.py
│   ├── services/            # 业务逻辑
│   │   ├── llm_client.py    # LLM 调用层（LangChain）
│   │   ├── format_service.py # Agent 循环（工具调用）
│   │   ├── wordfreq_service.py
│   │   ├── mindmap_service.py
│   │   └── learning_service.py
│   └── tools/
│       └── docx_tools.py    # 10 个文档操作工具
├── render.yaml              # Render 部署配置
├── runtime.txt              # Python 版本指定
├── .gitignore
└── README.md
```

## 技术栈

### 后端
- **FastAPI** — 异步 Web 框架
- **LangChain** + **langchain-openai** — LLM 调用与工具绑定
- **MIMO API** — OpenAI Chat Completions 兼容的大模型端点
- **python-docx** — Word 文档操作
- **pdfplumber** — PDF 文本提取
- **openpyxl** — Excel 生成

### 前端
- 纯 HTML + CSS + JavaScript，无框架依赖
- **markmap** — 思维导图渲染
- **mammoth.js** — Word 文档预览
- localStorage 存储会话 ID

## 核心设计

### LLM 调用层

所有 LLM 调用通过 `services/llm_client.py` 的 `chat()` 函数：

```python
def chat(messages: list, tools: list = None, model: str = None) -> dict
```

内部使用 LangChain `ChatOpenAI`，自动处理消息格式转换和工具绑定。

### Agent 工具调用

文档格式修改采用 Agent 循环（最多 10 轮迭代），支持 10 个工具：

`get_document_info` / `get_paragraph_text` / `search_text` / `replace_text` / `set_paragraph_bold` / `set_paragraph_alignment` / `set_paragraph_font_size` / `set_paragraph_font_name` / `set_paragraph_color` / `set_heading_level`

### 对话记忆

- 每个用户会话生成唯一 `session_id`（UUID），存入浏览器 localStorage
- 后端按 `session_id + 功能名` 独立维护对话历史
- 每次请求自动携带最近 10 轮对话作为上下文
- 临时文件 1 小时后自动清理

## 部署

项目支持部署到 [Render](https://render.com)：

1. 将代码推送到 GitHub
2. 在 Render 创建 Web Service，连接仓库
3. 设置环境变量 `MIMO_API_KEY`
4. Render 自动使用 `render.yaml` 和 `runtime.txt` 配置

## 注意事项

- 文件大小限制：10MB
- 仅支持 `.docx` 格式的格式修改
- 词频分析支持 `.docx` / `.pdf` / `.txt`
- 思维导图支持 `.docx` / `.txt`
