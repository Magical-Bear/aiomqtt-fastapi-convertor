import sys
import os

# 必须在所有异步导入之前设置事件循环策略（Windows兼容性）
if sys.platform.lower() == "win32" or os.name.lower() == "nt":
    import asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from dotenv import load_dotenv
load_dotenv()

import uvicorn
from fastapi import FastAPI
from middlewares.lifespan import mqtt_lifespan
from urls.v1 import v1_router


app = FastAPI(lifespan=mqtt_lifespan)
app.include_router(v1_router)


if __name__ == "__main__":
    # FastAPI 服务器运行在 BACKEND_PORT (默认 24009)
    # MCP Server 单独运行在另一个进程中
    backend_port = int(os.getenv("BACKEND_PORT", "24009"))
    uvicorn.run(app, host="0.0.0.0", port=backend_port)