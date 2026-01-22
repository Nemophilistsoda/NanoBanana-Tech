"""图像生成客户端 - 复用主目录逻辑，支持重试"""

import base64
import json
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

import requests
from rich.console import Console

from .config import NanoBananaConfig
from .prompt_builder import STYLE_PREFIX, NEGATIVE_PROMPT

# Windows 编码修复
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

console = Console()


@dataclass
class GenerationResult:
    """生成结果"""
    success: bool
    output_path: Optional[str] = None
    error: Optional[str] = None
    attempts: int = 1
    timestamp: str = ""
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


class ImageClient:
    """Nano Banana Pro 图像生成客户端"""

    def __init__(self, config: NanoBananaConfig, output_dir: Optional[Path] = None):
        """
        Args:
            config: 配置对象
            output_dir: 输出目录（可选，覆盖配置中的设置）
        """
        self.config = config
        self.api_key = config.api.api_key
        self.base_url = config.api.base_url
        self.model = config.api.image_model
        self.timeout = config.generation.timeout
        self.default_size = config.generation.default_size
        
        # 输出目录 - 确保转换为Path对象，处理字符串或Path对象
        if isinstance(output_dir, str):
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = output_dir or Path(config.output.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def set_output_dir(self, output_dir: Path):
        """设置输出目录"""
        # 确保输出目录是Path对象
        if isinstance(output_dir, str):
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        prompt: str,
        filename: str,
        negative_prompt: Optional[str] = None,
        size: Optional[str] = None,
        apply_style: bool = True,
        max_retries: int = 2,
    ) -> GenerationResult:
        """
        生成图像（支持重试）

        Args:
            prompt: 图像描述
            filename: 输出文件名
            negative_prompt: 负面提示词
            size: 图片尺寸
            apply_style: 是否应用风格前缀
            max_retries: 最大重试次数

        Returns:
            GenerationResult 对象
        """
        # 构建最终 prompt
        final_prompt = self._build_final_prompt(prompt, negative_prompt, apply_style)
        
        # 解析尺寸
        size = size or self.default_size
        
        console.print(f"\n[bold blue]{'='*60}[/bold blue]")
        console.print(f"[bold green][生成中][/bold green] {filename}")
        console.print(f"[dim][模型] {self.model}[/dim]")
        console.print(f"[dim][尺寸] {size}[/dim]")
        console.print(f"[dim][提示词] {prompt[:100]}...[/dim]")
        console.print(f"[bold blue]{'='*60}[/bold blue]")

        # 重试逻辑
        last_error = None
        for attempt in range(1, max_retries + 1):
            if attempt > 1:
                console.print(f"[yellow][重试 {attempt}/{max_retries}][/yellow]")
                time.sleep(2)  # 重试前等待

            result = self._do_generate(final_prompt, filename, size)
            
            if result.success:
                result.attempts = attempt
                return result
            
            last_error = result.error

        # 所有重试都失败
        return GenerationResult(
            success=False,
            error=last_error or "生成失败",
            attempts=max_retries,
        )

    def _build_final_prompt(
        self,
        prompt: str,
        negative_prompt: Optional[str],
        apply_style: bool,
    ) -> str:
        """构建最终 prompt"""
        parts = []
        
        # 风格前缀
        if apply_style and "publication-quality scientific infographic" not in prompt:
            parts.append(STYLE_PREFIX)
            parts.append("")
        
        # 主体 prompt
        parts.append(prompt)
        
        # 负面提示词
        neg = negative_prompt or NEGATIVE_PROMPT
        if neg:
            parts.append("")
            parts.append(f"NEGATIVE (avoid these): {neg}")
        
        return "\n".join(parts)

    def _do_generate(
        self,
        final_prompt: str,
        filename: str,
        size: str,
    ) -> GenerationResult:
        """执行单次生成"""
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": final_prompt}],
            "max_tokens": 4096,
        }

        try:
            response = requests.post(
                url, headers=headers, json=payload, timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                output_path = self._parse_response(data, filename)
                
                if output_path:
                    return GenerationResult(success=True, output_path=output_path)
                else:
                    return GenerationResult(success=False, error="无法从响应中提取图像")
            else:
                error_msg = f"API 返回 {response.status_code}: {response.text[:200]}"
                console.print(f"[bold red][错误][/bold red] {error_msg}")
                self._save_error(filename, response.status_code, response.text)
                return GenerationResult(success=False, error=error_msg)

        except requests.exceptions.Timeout:
            error_msg = f"请求超时 ({self.timeout}s)"
            console.print(f"[bold red][错误][/bold red] {error_msg}")
            return GenerationResult(success=False, error=error_msg)
        except Exception as e:
            error_msg = str(e)
            console.print(f"[bold red][错误][/bold red] {error_msg}")
            return GenerationResult(success=False, error=error_msg)

    def _parse_response(self, data: dict, filename: str) -> Optional[str]:
        """解析 API 响应，提取图像"""
        if "choices" not in data or len(data["choices"]) == 0:
            console.print(f"[yellow][警告][/yellow] 响应格式异常")
            return None

        message = data["choices"][0].get("message", {})
        content = message.get("content", "")

        if not content:
            console.print("[yellow][警告][/yellow] 响应内容为空")
            return None

        # 尝试提取 base64 图像
        base64_pattern = r"data:image/[^;]+;base64,([A-Za-z0-9+/=]+)"
        base64_match = re.search(base64_pattern, content)

        if base64_match:
            return self._save_base64_image(base64_match.group(1), filename)

        # 尝试提取 URL
        url_pattern = r"https?://[^\s\)\"']+\.(?:png|jpg|jpeg|webp|gif)"
        url_match = re.search(url_pattern, content, re.IGNORECASE)

        if url_match:
            return self._download_image(url_match.group(0), filename)

        # 尝试解析 JSON 格式
        try:
            content_json = json.loads(content)
            if isinstance(content_json, dict) and "image" in content_json:
                img_data = content_json["image"]
                if img_data.startswith("data:image"):
                    img_data = img_data.split(",")[1]
                return self._save_base64_image(img_data, filename)
        except json.JSONDecodeError:
            pass

        # 保存文本响应供调试
        text_path = self.output_dir / filename.replace(".png", "_response.txt")
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(content)
        console.print(f"[yellow][注意][/yellow] 模型返回文本，已保存到: {text_path}")
        return None

    def _save_base64_image(self, img_data: str, filename: str) -> Optional[str]:
        """保存 base64 图像"""
        try:
            img_bytes = base64.b64decode(img_data)
            output_path = self.output_dir / filename
            with open(output_path, "wb") as f:
                f.write(img_bytes)
            console.print(f"[bold green][✓ 成功][/bold green] 保存到: {output_path}")
            return str(output_path)
        except Exception as e:
            console.print(f"[bold red][错误][/bold red] 解码 base64 失败: {e}")
            return None

    def _download_image(self, url: str, filename: str) -> Optional[str]:
        """下载图像"""
        try:
            console.print(f"[dim][下载图片] {url[:60]}...[/dim]")
            img_response = requests.get(url, timeout=60)
            if img_response.status_code == 200:
                output_path = self.output_dir / filename
                with open(output_path, "wb") as f:
                    f.write(img_response.content)
                console.print(f"[bold green][✓ 成功][/bold green] 保存到: {output_path}")
                return str(output_path)
        except Exception as e:
            console.print(f"[bold red][错误][/bold red] 下载失败: {e}")
        return None

    def _save_error(self, filename: str, status_code: int, text: str):
        """保存错误信息"""
        error_path = self.output_dir / filename.replace(".png", "_error.txt")
        with open(error_path, "w", encoding="utf-8") as f:
            f.write(f"Status Code: {status_code}\n")
            f.write(f"Response Text: {text}")
