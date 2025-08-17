from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "File View & Analysis System"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # CORS settings
    allowed_origins: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    
    # File upload settings
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    upload_dir: str = "data"
    
    # Supported file formats
    supported_formats: List[str] = [
        ".csv", ".xlsx", ".xls", ".json", ".parquet", ".avro"
    ]
    
    # DuckDB settings
    duckdb_memory_limit: str = "2GB"
    duckdb_threads: int = 4
    
    class Config:
        env_file = ".env"

settings = Settings()