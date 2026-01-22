"""
NanoBanana Tech Web - FastAPI 主应用
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pathlib import Path
import sys

# 添加项目根目录到路径，以便导入核心模块
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from web.api.routes import upload, traditional, methodology, tasks
from web.api.deps import lifespan

app = FastAPI(
    title="NanoBanana Tech Web",
    description="AI论文图生成器 - 增强版Web界面",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS配置（开发环境允许所有来源）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务
static_path = Path(__file__).parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=static_path, html=True), name="static")

# 注册API路由
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(traditional.router, prefix="/api", tags=["Traditional"])
app.include_router(methodology.router, prefix="/api", tags=["Methodology"])
app.include_router(tasks.router, prefix="/api", tags=["Tasks"])


@app.get("/", include_in_schema=False)
async def root():
    """根路径重定向到主页面"""
    return RedirectResponse(url="/static/index.html")


@app.get("/api/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
