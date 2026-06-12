import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# 创建 FastAPI 应用实例
app = FastAPI()

# Render 部署时通过 FRONTEND_ORIGINS 指定允许访问后端的前端域名。
default_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5500",
    "http://127.0.0.1:8000",
]
frontend_origins = [
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGINS", ",".join(default_origins)).split(",")
    if origin.strip()
]

# 配置 CORS，允许前端网页向后端发送请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=False,
    allow_methods=["*"],  # 允许所有 HTTP 方法，例如 GET、POST、OPTIONS
    allow_headers=["*"],  # 允许前端发送所有请求头
)


# 定义前端提交过来的 JSON 数据结构
class SurveyData(BaseModel):
    name: str
    country: str
    loneliness: str
    comment: str = ""


# 定义返回给前端的调查结果结构
class SurveyResult(BaseModel):
    name: str
    country: str
    loneliness: str
    comment: str


# 定义 /submit 接口返回的 JSON object 结构，方便 FastAPI docs 正确显示
class SubmitResponse(BaseModel):
    status: str
    message: str
    survey_result: SurveyResult
    summary: str


@app.get("/health")
async def health_check():
    return {"status": "ok"}


# 创建 POST 接口，前端可以向 /submit 提交数据
@app.post("/submit", response_model=SubmitResponse)
async def submit(survey_data: SurveyData):
    # 将收到的数据整理成详细的调查结果
    survey_result = {
        "name": survey_data.name,
        "country": survey_data.country,
        "loneliness": survey_data.loneliness,
        "comment": survey_data.comment,
    }

    # 在 Terminal 中立刻打印详细调查结果，方便后端查看前端提交的数据
    print("==============================")
    print("收到新的前端调查提交")
    print(f"姓名：{survey_data.name}")
    print(f"留学国家：{survey_data.country}")
    print(f"孤独频率：{survey_data.loneliness}")
    print(f"补充意见：{survey_data.comment}")
    print("==============================")

    # 返回 JSON object，不返回普通字符串
    return {
        "status": "success",
        "message": "提交成功，服务器已收到你的调查",
        "survey_result": survey_result,
        "summary": f"感谢 {survey_data.name} 来自 {survey_data.country} 的提交，你的孤独频率选择是 {survey_data.loneliness}。",
    }
