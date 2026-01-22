"""配置加载模块"""

import json
import sys
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class ApiConfig(BaseModel):
    """API 配置"""
    api_key: str = Field(..., description="API 密钥")
    base_url: str = Field(default="https://www.dmxapi.cn/v1", description="API Base URL")
    plan_model: str = Field(default="gemini-3-flash-preview", description="规划模型")
    image_model: str = Field(default="gemini-3-pro-image-preview", description="生图模型")


class OutputConfig(BaseModel):
    """输出配置"""
    output_dir: str = Field(default="./output", description="输出目录")
    image_format: str = Field(default="png", description="图片格式")
    save_manifest: bool = Field(default=True, description="是否保存 manifest")


class GenerationConfig(BaseModel):
    """生成配置"""
    default_size: str = Field(default="2048x2048", description="默认图片尺寸")
    quality: int = Field(default=95, ge=1, le=100, description="图片质量")
    timeout: int = Field(default=180, ge=10, le=600, description="请求超时(秒)")


class StyleConfig(BaseModel):
    """样式配置"""
    theme: str = Field(default="nature_white_vector", description="主题风格")
    language: str = Field(default="en", description="语言 zh|en")
    font_hint: str = Field(default="sans-serif", description="字体提示")


class NanoBananaConfig(BaseModel):
    """完整配置"""
    api: ApiConfig
    output: OutputConfig = Field(default_factory=OutputConfig)
    generation: GenerationConfig = Field(default_factory=GenerationConfig)
    style: StyleConfig = Field(default_factory=StyleConfig)


def load_config(config_path: Optional[str] = None) -> NanoBananaConfig:
    """
    加载配置文件
    
    Args:
        config_path: 配置文件路径，默认查找 config.json
        
    Returns:
        NanoBananaConfig 实例
    """
    if config_path is None:
        # 默认查找顺序
        search_paths = [
            Path("config.json"),
            Path("nanobanana-tech/config.json"),
            Path.home() / ".nanobanana" / "config.json",
        ]
        for p in search_paths:
            if p.exists():
                config_path = str(p)
                break
    
    if config_path is None or not Path(config_path).exists():
        print(f"[错误] 配置文件不存在: {config_path}", file=sys.stderr)
        print("请复制 config.example.json 为 config.json 并填入 API Key", file=sys.stderr)
        sys.exit(1)
    
    with open(config_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    return NanoBananaConfig(**data)


def ensure_output_dir(config: NanoBananaConfig) -> Path:
    """确保输出目录存在"""
    output_dir = Path(config.output.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir
