# Internship Experience Optimizer

一个实习经历优化器：用户输入口语化经历，FastAPI 后端调用 OpenAI，将内容改写为 3 条专业英文简历 bullet，严格遵循 STAR 法则，并且每条都以动作动词开头。

## Project Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── schemas.py
│   │   ├── settings.py
│   │   └── services/openai_optimizer.py
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── index.html
│       ├── app.js
│       └── styles.css
├── render.yaml
└── .env.example
```

## Local Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
```

填入真实的 `OPENAI_API_KEY` 后启动。默认使用 OpenAI 官方 API 地址；如需代理或兼容 OpenAI 协议的网关，可以在 `.env` 中配置 `OPENAI_BASE_URL`。

`OPENAI_API_MODE` 支持：

- `auto`：默认模式，优先使用 Responses API，遇到兼容网关不支持 `/responses` 时回退到 Chat Completions。
- `responses`：强制使用 OpenAI Responses API。
- `chat_completions`：强制使用 OpenAI-compatible Chat Completions，适合 DeepSeek 等兼容服务。

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

打开 `http://localhost:8000`。

## PostgreSQL Initialization

在 `.env` 中配置 `DATABASE_URL`，然后执行：

```bash
python -m backend.scripts.init_db
```

脚本会创建 `internship_history` 表，并自动插入一条测试数据。数据库地址只从环境变量读取，不应硬编码或提交到 Git。

## API

`POST /api/optimize`

```json
{
  "experience": "我在一家电商公司实习，主要帮运营整理数据，做日报，也和产品同学沟通需求。",
  "target_role": "Business Analyst Intern",
  "tone": "impact-focused"
}
```

`GET /history`（同时兼容 `GET /api/history`）

返回 `internship_history` 表的全部记录，并按 `created_at` 倒序排列：

```json
[
  {
    "id": 1,
    "raw_text": "中文原话",
    "ai_result": "English result",
    "created_at": "2026-06-18T10:30:00Z"
  }
]
```

返回固定 3 条优化结果：

```json
{
  "results": [
    {
      "bullet": "Analyzed daily e-commerce operations data to identify performance patterns, enabling product and operations teams to prioritize workflow improvements.",
      "star": "Situation/Task: ... Action: ... Result: ..."
    }
  ]
}
```

## Render Deployment

本项目使用单个 Render Web Service：FastAPI 同时提供 API 和前端静态页面。

1. 将代码推送到 GitHub/GitLab/Bitbucket。
2. 在 Render 选择 Blueprint，使用仓库里的 `render.yaml`。
3. 首次创建服务时，在 Dashboard 填入 `OPENAI_API_KEY`。如需自定义 API 网关，也填入 `OPENAI_BASE_URL`。兼容服务可将 `OPENAI_API_MODE` 设为 `chat_completions`。`render.yaml` 使用 `sync: false`，不会把密钥或私有网关地址写入代码。
4. 部署完成后访问 Render 分配的 URL。

需要修改模型时，在 Render 环境变量里调整 `OPENAI_MODEL`。
