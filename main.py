"""
体重控制 & 饮食运动规划程序
FastAPI 入口文件
"""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import init_db

app = FastAPI(title="体重控制与饮食运动规划", version="1.0.0")

# 初始化数据库
init_db()

# 导入路由
from services.weight_service import router as weight_router
from services.diet_service import router as diet_router
from services.exercise_service import router as exercise_router
from services.stats_service import router as stats_router

# 注册 API 路由
app.include_router(weight_router, prefix="/api")
app.include_router(diet_router, prefix="/api")
app.include_router(exercise_router, prefix="/api")
app.include_router(stats_router, prefix="/api")

# 挂载静态文件
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
