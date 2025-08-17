import os
import requests
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import urlparse
from app.models.schemas import SupportedFormat, FileSource
from app.config.settings import settings

def detect_file_format(filename: str) -> Optional[SupportedFormat]:
    """检测文件格式"""
    ext = Path(filename).suffix.lower()
    
    format_mapping = {
        '.csv': SupportedFormat.CSV,
        '.xlsx': SupportedFormat.EXCEL,
        '.xls': SupportedFormat.EXCEL,
        '.json': SupportedFormat.JSON,
        '.parquet': SupportedFormat.PARQUET,
        '.avro': SupportedFormat.AVRO
    }
    
    return format_mapping.get(ext)

def is_supported_format(filename: str) -> bool:
    """检查是否为支持的文件格式"""
    return detect_file_format(filename) is not None

def get_file_size(file_path: str) -> int:
    """获取文件大小"""
    return os.path.getsize(file_path)

def ensure_upload_dir() -> str:
    """确保上传目录存在"""
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(exist_ok=True)
    return str(upload_dir)

def download_file_from_url(url: str, filename: Optional[str] = None) -> Tuple[str, str]:
    """从URL下载文件
    
    Returns:
        Tuple[str, str]: (local_file_path, original_filename)
    """
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    # 从URL或Content-Disposition头获取文件名
    if not filename:
        content_disposition = response.headers.get('content-disposition')
        if content_disposition:
            import re
            filename_match = re.findall('filename="(.+)"', content_disposition)
            if filename_match:
                filename = filename_match[0]
        
        if not filename:
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            if not filename or '.' not in filename:
                # 如果无法从URL获取文件名，使用默认名称
                filename = "downloaded_file.csv"
    
    # 确保文件名是支持的格式
    if not is_supported_format(filename):
        raise ValueError(f"Unsupported file format: {filename}")
    
    # 保存文件到本地
    upload_dir = ensure_upload_dir()
    local_path = os.path.join(upload_dir, filename)
    
    # 如果文件已存在，添加时间戳
    if os.path.exists(local_path):
        import time
        name, ext = os.path.splitext(filename)
        timestamp = int(time.time())
        filename = f"{name}_{timestamp}{ext}"
        local_path = os.path.join(upload_dir, filename)
    
    with open(local_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    return local_path, filename

def validate_file_size(file_size: int) -> bool:
    """验证文件大小是否在允许范围内"""
    return file_size <= settings.max_file_size

def clean_table_name(filename: str) -> str:
    """清理表名，移除特殊字符"""
    import re
    # 移除文件扩展名
    name = Path(filename).stem
    # 只保留字母、数字和下划线
    clean_name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    # 确保以字母开头
    if clean_name and clean_name[0].isdigit():
        clean_name = f"table_{clean_name}"
    return clean_name or "unnamed_table"