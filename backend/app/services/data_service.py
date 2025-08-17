from typing import List, Dict, Any, Optional
from datetime import datetime
from app.models.schemas import (
    FileInfo, TableInfo, TableStats, QueryRequest, QueryResponse, 
    URLDataRequest, SupportedFormat, FileSource
)
from app.utils.duckdb_utils import db_manager
from app.utils.file_utils import (
    detect_file_format, get_file_size, clean_table_name, 
    download_file_from_url, validate_file_size
)
from app.config.settings import settings

class DataService:
    def __init__(self):
        self.tables: Dict[str, FileInfo] = {}
    

    
    def upload_file(self, file_path: str, original_filename: str) -> TableInfo:
        """处理文件上传"""
        # 检测文件格式
        file_format = detect_file_format(original_filename)
        if not file_format:
            raise ValueError(f"Unsupported file format: {original_filename}")
        
        # 验证文件大小
        file_size = get_file_size(file_path)
        if not validate_file_size(file_size):
            raise ValueError(f"File size exceeds maximum limit of {settings.max_file_size} bytes")
        
        # 生成表名
        table_name = clean_table_name(original_filename)
        
        # 确保表名唯一
        original_table_name = table_name
        counter = 1
        while table_name in self.tables:
            table_name = f"{original_table_name}_{counter}"
            counter += 1
        
        # 加载数据到DuckDB
        success = db_manager.load_file_to_table(file_path, table_name, file_format)
        if not success:
            raise RuntimeError(f"Failed to load file {original_filename} into database")
        
        # 创建文件信息
        file_info = FileInfo(
            filename=original_filename,
            size=file_size,
            format=file_format,
            source=FileSource.UPLOAD,
            upload_time=datetime.now().isoformat()
        )
        
        # 保存表信息
        self.tables[table_name] = file_info
        
        # 获取表列信息
        columns = db_manager.get_table_columns(table_name)
        row_count = db_manager.get_table_data(table_name, page=1, page_size=1)["total_rows"]
        
        return TableInfo(
            name=table_name,
            columns=columns,
            row_count=row_count,
            file_info=file_info
        )
    
    def load_from_url(self, url_request: URLDataRequest) -> TableInfo:
        """从URL加载数据"""
        url = str(url_request.url)
        
        # 检测文件格式
        if url_request.format:
            file_format = url_request.format
        else:
            file_format = detect_file_format(url)
            if not file_format:
                # 尝试从URL路径检测
                from urllib.parse import urlparse
                parsed = urlparse(url)
                file_format = detect_file_format(parsed.path)
                if not file_format:
                    raise ValueError(f"Cannot detect file format from URL: {url}")
        
        # 生成表名
        if url_request.table_name:
            table_name = clean_table_name(url_request.table_name)
        else:
            from urllib.parse import urlparse
            import os
            parsed = urlparse(url)
            filename = os.path.basename(parsed.path) or "url_data"
            table_name = clean_table_name(filename)
        
        # 确保表名唯一
        original_table_name = table_name
        counter = 1
        while table_name in self.tables:
            table_name = f"{original_table_name}_{counter}"
            counter += 1
        
        # 尝试直接从URL加载数据
        success = db_manager.load_url_to_table(url, table_name, file_format)
        if not success:
            raise RuntimeError(f"Failed to load data from URL: {url}")
        
        # 创建文件信息
        file_info = FileInfo(
            filename=f"url_data_{table_name}",
            size=0,  # URL数据无法预先知道大小
            format=file_format,
            source=FileSource.URL,
            url=url_request.url,
            upload_time=datetime.now().isoformat()
        )
        
        # 保存表信息
        self.tables[table_name] = file_info
        
        # 获取表列信息
        columns = db_manager.get_table_columns(table_name)
        row_count = db_manager.get_table_data(table_name, page=1, page_size=1)["total_rows"]
        
        return TableInfo(
            name=table_name,
            columns=columns,
            row_count=row_count,
            file_info=file_info
        )
    
    def get_tables(self) -> List[TableInfo]:
        """获取所有表信息"""
        table_names = db_manager.get_table_names()
        tables = []
        
        for table_name in table_names:
            if table_name in self.tables:
                file_info = self.tables[table_name]
                columns = db_manager.get_table_columns(table_name)
                row_count = db_manager.get_table_data(table_name, page=1, page_size=1)["total_rows"]
                
                tables.append(TableInfo(
                    name=table_name,
                    columns=columns,
                    row_count=row_count,
                    file_info=file_info
                ))
        
        return tables
    
    def get_table_data(self, table_name: str, page: int = 1, page_size: int = 100,
                      order_by: Optional[str] = None, order_desc: bool = False) -> QueryResponse:
        """获取表数据"""
        if table_name not in self.tables:
            raise ValueError(f"Table {table_name} not found")
        
        result = db_manager.get_table_data(table_name, page, page_size, order_by, order_desc)
        
        return QueryResponse(
            data=result["data"],
            total_rows=result["total_rows"],
            page=result["page"],
            page_size=result["page_size"],
            total_pages=result["total_pages"]
        )
    
    def get_table_stats(self, table_name: str) -> TableStats:
        """获取表统计信息"""
        if table_name not in self.tables:
            raise ValueError(f"Table {table_name} not found")
        
        return db_manager.get_table_stats(table_name)
    
    def query_table(self, request: QueryRequest) -> QueryResponse:
        """查询表数据（支持筛选）"""
        if request.table_name not in self.tables:
            raise ValueError(f"Table {request.table_name} not found")
        
        # 构建查询语句
        query = f"SELECT * FROM {request.table_name}"
        
        # 添加筛选条件
        if request.filters:
            conditions = []
            for filter_cond in request.filters:
                column = filter_cond.column
                operator = filter_cond.operator
                value = filter_cond.value
                
                if operator == "eq":
                    conditions.append(f"{column} = '{value}'")
                elif operator == "ne":
                    conditions.append(f"{column} != '{value}'")
                elif operator == "gt":
                    conditions.append(f"{column} > '{value}'")
                elif operator == "lt":
                    conditions.append(f"{column} < '{value}'")
                elif operator == "contains":
                    conditions.append(f"{column} LIKE '%{value}%'")
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        # 添加排序
        if request.order_by:
            direction = "DESC" if request.order_desc else "ASC"
            query += f" ORDER BY {request.order_by} {direction}"
        
        # 添加分页
        offset = (request.page - 1) * request.page_size
        query += f" LIMIT {request.page_size} OFFSET {offset}"
        
        # 执行查询
        data = db_manager.execute_query(query)
        
        # 获取总行数（不包含分页）
        count_query = f"SELECT COUNT(*) as count FROM {request.table_name}"
        if request.filters:
            conditions = []
            for filter_cond in request.filters:
                column = filter_cond.column
                operator = filter_cond.operator
                value = filter_cond.value
                
                if operator == "eq":
                    conditions.append(f"{column} = '{value}'")
                elif operator == "ne":
                    conditions.append(f"{column} != '{value}'")
                elif operator == "gt":
                    conditions.append(f"{column} > '{value}'")
                elif operator == "lt":
                    conditions.append(f"{column} < '{value}'")
                elif operator == "contains":
                    conditions.append(f"{column} LIKE '%{value}%'")
            
            if conditions:
                count_query += " WHERE " + " AND ".join(conditions)
        
        total_rows = db_manager.execute_query(count_query)[0]["count"]
        total_pages = (total_rows + request.page_size - 1) // request.page_size
        
        return QueryResponse(
            data=data,
            total_rows=total_rows,
            page=request.page,
            page_size=request.page_size,
            total_pages=total_pages
        )
    
    def delete_table(self, table_name: str) -> bool:
        """删除表"""
        if table_name not in self.tables:
            raise ValueError(f"Table {table_name} not found")
        
        success = db_manager.drop_table(table_name)
        if success:
            del self.tables[table_name]
        
        return success

# 全局数据服务实例
data_service = DataService()