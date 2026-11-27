import json
import httpx
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles

# Ollama 后端地址
BACKEND_URL = "http://127.0.0.1:11434"
# 简单约定的密钥，同学调用时必须带上
THE_API_KEY = "123456"

app = FastAPI(title="Qwen3.5 Chat API")

# 允许跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态目录
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index():
    """根路径返回聊天页面"""
    return FileResponse("static/index.html")


@app.post("/v1/chat/completions")
async def chat_completions(
    request: dict,
    authorization: str | None = Header(default=None),
):
    if authorization != f"Bearer {THE_API_KEY}":
        raise HTTPException(status_code=401, detail="API Key 不对")

    # 强制流式
    request["stream"] = True

    async def stream_generator():
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{BACKEND_URL}/v1/chat/completions",
                json=request,
            ) as response:
                # 后端报错时，把错误内容以 SSE 形式回给前端，方便排查
                if response.status_code != 200:
                    body = await response.aread()
                    msg = body.decode("utf-8", "ignore")
                    yield f"data: {json.dumps({'error': msg}, ensure_ascii=False)}\n\n"
                    yield "data: [DONE]\n\n"
                    return

                async for chunk in response.aiter_bytes():
                    yield chunk

    return StreamingResponse(
        stream_generator(),
        media_type="text/event-stream",
    )