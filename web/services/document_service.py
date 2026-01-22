"""
文档服务 - 处理文档上传和解析
"""

import uuid
from pathlib import Path
from typing import Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
import re


@dataclass
class DocumentInfo:
    """文档信息"""
    doc_id: str
    filename: str
    file_path: Path
    content: str
    word_count: int
    detected_language: str
    uploaded_at: str = field(default_factory=lambda: datetime.now().isoformat())


class DocumentService:
    """文档上传和解析服务"""

    SUPPORTED_EXTENSIONS = {'.txt', '.md', '.pdf'}

    def __init__(self, upload_dir: Path):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.documents: Dict[str, DocumentInfo] = {}

    async def save_upload(self, file) -> DocumentInfo:
        """
        保存上传文件并解析内容

        Args:
            file: FastAPI UploadFile对象

        Returns:
            DocumentInfo: 文档信息

        Raises:
            ValueError: 不支持的文件格式
        """
        # 验证文件扩展名
        ext = Path(file.filename).suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"不支持的文件格式: {ext}。支持的格式: {', '.join(self.SUPPORTED_EXTENSIONS)}")

        # 生成唯一ID并保存文件
        doc_id = str(uuid.uuid4())
        save_path = self.upload_dir / f"{doc_id}{ext}"

        content_bytes = await file.read()
        with open(save_path, 'wb') as f:
            f.write(content_bytes)

        # 提取文本内容
        text_content = self._extract_text(save_path, ext)

        # 检测语言
        language = self._detect_language(text_content)

        # 创建文档信息
        doc_info = DocumentInfo(
            doc_id=doc_id,
            filename=file.filename,
            file_path=save_path,
            content=text_content,
            word_count=len(text_content),
            detected_language=language,
        )

        self.documents[doc_id] = doc_info
        return doc_info

    def _extract_text(self, path: Path, ext: str) -> str:
        """从文件提取文本"""
        if ext == '.pdf':
            return self._extract_pdf(path)
        else:
            # txt 和 md 文件直接读取
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()
            except UnicodeDecodeError:
                # 尝试其他编码
                with open(path, 'r', encoding='gbk') as f:
                    return f.read()

    def _extract_pdf(self, path: Path) -> str:
        """从PDF提取文本"""
        try:
            import PyPDF2
            text_parts = []
            with open(path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
            return '\n'.join(text_parts)
        except ImportError:
            raise ImportError("需要安装 PyPDF2: pip install PyPDF2")
        except Exception as e:
            raise ValueError(f"PDF解析失败: {str(e)}")

    def _detect_language(self, text: str) -> str:
        """简单的语言检测"""
        # 统计中文字符比例
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        total_chars = len(text.replace(' ', '').replace('\n', ''))

        if total_chars == 0:
            return 'unknown'

        chinese_ratio = chinese_chars / total_chars
        return 'zh' if chinese_ratio > 0.1 else 'en'

    def get_document(self, doc_id: str) -> Optional[DocumentInfo]:
        """获取文档信息"""
        return self.documents.get(doc_id)

    def get_content(self, doc_id: str) -> str:
        """获取文档内容"""
        doc = self.get_document(doc_id)
        if doc is None:
            raise ValueError(f"文档不存在: {doc_id}")
        return doc.content

    def delete_document(self, doc_id: str) -> bool:
        """删除文档"""
        doc = self.documents.pop(doc_id, None)
        if doc and doc.file_path.exists():
            doc.file_path.unlink()
            return True
        return False
