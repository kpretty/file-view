from typing import List, Optional, Any, Dict
from pydantic import BaseModel, HttpUrl
from enum import Enum


class FileSource(str, Enum):
    UPLOAD = "upload"
    URL = "url"


class SupportedFormat(str, Enum):
    CSV = "csv"
    EXCEL = "excel"
    JSON = "json"
    PARQUET = "parquet"
    AVRO = "avro"


class FileInfo(BaseModel):
    filename: str
    size: int
    format: SupportedFormat
    source: FileSource
    url: Optional[HttpUrl] = None
    upload_time: str


class TableInfo(BaseModel):
    name: str
    columns: List[str]
    row_count: int
    file_info: FileInfo


class ColumnStats(BaseModel):
    name: str
    data_type: str
    null_count: int
    unique_count: int
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    avg_value: Optional[float] = None


class TableStats(BaseModel):
    table_name: str
    total_rows: int
    total_columns: int
    numeric_columns: int
    text_columns: int
    columns: List[ColumnStats]


class FilterCondition(BaseModel):
    column: str
    operator: str  # eq, ne, gt, lt, contains
    value: str


class QueryRequest(BaseModel):
    table_name: str
    filters: Optional[List[FilterCondition]] = None
    page: int = 1
    page_size: int = 100
    order_by: Optional[str] = None
    order_desc: bool = False


class URLDataRequest(BaseModel):
    url: HttpUrl
    table_name: Optional[str] = None
    format: Optional[SupportedFormat] = None


class QueryResponse(BaseModel):
    data: List[Dict[str, Any]]
    total_rows: int
    page: int
    page_size: int
    total_pages: int
