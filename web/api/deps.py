"""
依赖注入模块 - 管理配置和服务实例
"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Depends

# 全局服务实例
_document_service: Optional["DocumentService"] = None
_task_manager: Optional["TaskManager"] = None
_config = None


def get_project_root() -> Path:
    """获取项目根目录"""
    return Path(__file__).parent.parent.parent


def load_app_config():
    """加载应用配置"""
    global _config
    if _config is None:
        import sys
        project_root = get_project_root()
        sys.path.insert(0, str(project_root / "src"))

        from nanobanana_tech.core.config import load_config
        config_path = project_root / "config.json"
        _config = load_config(str(config_path))
    return _config


def get_config():
    """获取配置（依赖注入）"""
    return load_app_config()


def get_document_service() -> "DocumentService":
    """获取文档服务实例（依赖注入）"""
    global _document_service
    if _document_service is None:
        from web.services.document_service import DocumentService
        upload_dir = get_project_root() / "web" / "uploads"
        _document_service = DocumentService(upload_dir)
    return _document_service


def get_task_manager() -> "TaskManager":
    """获取任务管理器实例（依赖注入）"""
    global _task_manager
    if _task_manager is None:
        from web.services.task_manager import TaskManager
        config = load_app_config()
        doc_service = get_document_service()
        output_dir = get_project_root() / "web" / "outputs"
        _task_manager = TaskManager(config, doc_service, output_dir)
    return _task_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    print("NanoBanana Tech Web 正在启动...")

    # 确保上传和输出目录存在
    project_root = get_project_root()
    (project_root / "web" / "uploads").mkdir(parents=True, exist_ok=True)
    (project_root / "web" / "outputs").mkdir(parents=True, exist_ok=True)
    (project_root / "web" / "static" / "assets" / "previews").mkdir(parents=True, exist_ok=True)

    # 预加载配置
    load_app_config()

    print("NanoBanana Tech Web 启动完成！")
    print("访问 http://localhost:8000 开始使用")

    yield

    # 关闭时清理
    print("NanoBanana Tech Web 正在关闭...")
