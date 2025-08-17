from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from app.models.schemas import (
    TableInfo, TableStats, QueryRequest, QueryResponse, URLDataRequest
)
from app.services.data_service import data_service
from app.utils.file_utils import ensure_upload_dir, is_supported_format
from app.config.settings import settings
import os
import tempfile

router = APIRouter(prefix="/api", tags=["data"])

@router.post("/upload", response_model=TableInfo)
async def upload_file(file: UploadFile = File(...)):
    """上传文件并加载到数据库"""
    try:
        # 验证文件格式
        if not is_supported_format(file.filename):
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file format. Supported formats: {settings.supported_formats}"
            )
        
        # 验证文件大小
        if file.size and file.size > settings.max_file_size:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum limit of {settings.max_file_size} bytes"
            )
        
        # 使用临时文件处理上传，不保存到磁盘
        import tempfile
        import os
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # 处理文件上传（使用临时文件）
            table_info = data_service.upload_file(temp_file_path, file.filename)
        finally:
            # 删除临时文件
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
        
        return table_info
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/load-url", response_model=TableInfo)
async def load_from_url(request: URLDataRequest):
    """从URL加载数据"""
    try:
        table_info = data_service.load_from_url(request)
        return table_info
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/tables", response_model=List[TableInfo])
async def get_tables():
    """获取所有表信息"""
    try:
        return data_service.get_tables()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/tables/{table_name}/data", response_model=QueryResponse)
async def get_table_data(
    table_name: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    order_by: str = Query(None),
    order_desc: bool = Query(False)
):
    """获取表数据（分页）"""
    try:
        return data_service.get_table_data(
            table_name=table_name,
            page=page,
            page_size=page_size,
            order_by=order_by,
            order_desc=order_desc
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/tables/{table_name}/stats", response_model=TableStats)
async def get_table_stats(table_name: str):
    """获取表统计信息"""
    try:
        return data_service.get_table_stats(table_name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/tables/query", response_model=QueryResponse)
async def query_table(request: QueryRequest):
    """查询表数据（支持筛选）"""
    try:
        return data_service.query_table(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.delete("/tables/{table_name}")
async def delete_table(table_name: str):
    """删除表"""
    try:
        success = data_service.delete_table(table_name)
        if success:
            return {"message": f"Table {table_name} deleted successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to delete table")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version
    }