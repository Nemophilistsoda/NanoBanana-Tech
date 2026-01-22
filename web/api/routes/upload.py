"""
文档上传API路由
"""

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from web.api.deps import get_document_service
from web.models.schemas import UploadResponse, ErrorResponse

router = APIRouter()


@router.post(
    "/upload",
    response_model=UploadResponse,
    responses={400: {"model": ErrorResponse}},
    summary="上传文档",
    description="上传txt、md或PDF文档，返回文档ID用于后续生成",
)
async def upload_document(
    file: UploadFile = File(...),
    doc_service=Depends(get_document_service),
):
    """
    上传论文/研究想法文档

    - **file**: 支持 .txt, .md, .pdf 格式
    - 返回: 文档ID、预览内容、字数统计等信息
    """
    try:
        doc_info = await doc_service.save_upload(file)

        # 生成内容预览（前500字符）
        content_preview = doc_info.content[:500]
        if len(doc_info.content) > 500:
            content_preview += "..."

        return UploadResponse(
            status="success",
            document_id=doc_info.doc_id,
            filename=doc_info.filename,
            content_preview=content_preview,
            word_count=doc_info.word_count,
            detected_language=doc_info.detected_language,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.get(
    "/documents/{document_id}",
    summary="获取文档信息",
)
async def get_document_info(
    document_id: str,
    doc_service=Depends(get_document_service),
):
    """获取已上传文档的信息"""
    doc_info = doc_service.get_document(document_id)
    if doc_info is None:
        raise HTTPException(status_code=404, detail="文档不存在")

    content_preview = doc_info.content[:500]
    if len(doc_info.content) > 500:
        content_preview += "..."

    return {
        "document_id": doc_info.doc_id,
        "filename": doc_info.filename,
        "content_preview": content_preview,
        "word_count": doc_info.word_count,
        "detected_language": doc_info.detected_language,
        "uploaded_at": doc_info.uploaded_at,
    }


@router.delete(
    "/documents/{document_id}",
    summary="删除文档",
)
async def delete_document(
    document_id: str,
    doc_service=Depends(get_document_service),
):
    """删除已上传的文档"""
    success = doc_service.delete_document(document_id)
    if not success:
        raise HTTPException(status_code=404, detail="文档不存在")
    return {"status": "success", "message": "文档已删除"}
