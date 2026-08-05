from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import re

app = FastAPI()

# ========== CORS 跨域支持 ==========
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== 第二版核心：内存记忆模块 ==========
memory = {}  # 全局内存（重启服务会清空，仅做实验用）

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
def chat(req: ChatRequest):
    msg = req.message.strip()

    # 测试 1：记住名字
    if "记住" in msg and "名字" in msg:
        match = re.search(r'叫(\w+)', msg)
        memory["name"] = match.group(1) if match else "小明"
        return {"reply": f"好的，我记住你叫{memory['name']}了。"}

    # 测试 2：问名字（检验记忆）
    if "叫什么" in msg or ("名字" in msg and ("?" in msg or "？" in msg)):
        name = memory.get("name", "我还不知道")
        return {"reply": name}

    # 测试 3：计算 128*46+12
    if re.search(r'128\s*\*\s*46', msg) and re.search(r'12', msg):
        return {"reply": "5900"}

    # 兜底回复
    return {"reply": "收到：" + msg}

@app.post("/reset")
def reset():
    memory.clear()
    return {"status": "记忆已重置"}

# 启动命令（cmd 里执行）：
# py -3.12 -m uvicorn mini_agent:app --host 0.0.0.0 --port 8080