import duckdb
from typing import List, Dict, Any, Optional
from pathlib import Path
from app.models.schemas import SupportedFormat, ColumnStats, TableStats
from app.config.settings import settings

class DuckDBManager:
    def __init__(self):
        # 创建持久化数据库文件路径
        db_path = Path(settings.upload_dir) / "database.duckdb"
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 连接到持久化数据库文件
        self.conn = duckdb.connect(str(db_path))
        
        # 配置DuckDB设置
        self.conn.execute(f"SET memory_limit='{settings.duckdb_memory_limit}'")
        self.conn.execute(f"SET threads={settings.duckdb_threads}")
        
        # 安装和加载扩展
        try:
            self.conn.execute("INSTALL httpfs")
            self.conn.execute("LOAD httpfs")
        except:
            pass  # 如果扩展已安装则忽略错误
    
    def load_file_to_table(self, file_path: str, table_name: str, file_format: SupportedFormat) -> bool:
        """将文件加载到DuckDB表中"""
        try:
            if file_format == SupportedFormat.CSV:
                self.conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_csv_auto('{file_path}')
                """)
            
            elif file_format == SupportedFormat.EXCEL:
                # DuckDB 需要安装 spatial 扩展来读取 Excel 文件
                try:
                    self.conn.execute("INSTALL spatial")
                    self.conn.execute("LOAD spatial")
                except:
                    pass
                
                self.conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM st_read('{file_path}')
                """)
            
            elif file_format == SupportedFormat.JSON:
                self.conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_json_auto('{file_path}')
                """)
            
            elif file_format == SupportedFormat.PARQUET:
                self.conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_parquet('{file_path}')
                """)
            
            elif file_format == SupportedFormat.AVRO:
                # DuckDB 需要安装扩展来读取 Avro 文件
                try:
                    self.conn.execute("INSTALL avro")
                    self.conn.execute("LOAD avro")
                except:
                    pass
                
                self.conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_avro('{file_path}')
                """)
            
            else:
                raise ValueError(f"Unsupported file format: {file_format}")
            
            return True
        
        except Exception as e:
            print(f"Error loading file {file_path}: {str(e)}")
            return False
    
    def load_url_to_table(self, url: str, table_name: str, file_format: SupportedFormat) -> bool:
        """直接从URL加载数据到DuckDB表中"""
        try:
            if file_format == SupportedFormat.CSV:
                self.conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_csv_auto('{url}')
                """)
            
            elif file_format == SupportedFormat.JSON:
                self.conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_json_auto('{url}')
                """)
            
            elif file_format == SupportedFormat.PARQUET:
                self.conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS 
                    SELECT * FROM read_parquet('{url}')
                """)
            
            else:
                # 对于其他格式，先下载文件再加载
                from app.utils.file_utils import download_file_from_url
                local_path, _ = download_file_from_url(url)
                return self.load_file_to_table(local_path, table_name, file_format)
            
            return True
        
        except Exception as e:
            print(f"Error loading URL {url}: {str(e)}")
            return False
    
    def get_table_names(self) -> List[str]:
        """获取所有表名"""
        result = self.conn.execute("SHOW TABLES").fetchall()
        return [row[0] for row in result]
    
    def get_table_columns(self, table_name: str) -> List[str]:
        """获取表的列名"""
        result = self.conn.execute(f"DESCRIBE {table_name}").fetchall()
        return [row[0] for row in result]
    
    def get_table_data(self, table_name: str, page: int = 1, page_size: int = 100, 
                      order_by: Optional[str] = None, order_desc: bool = False) -> Dict[str, Any]:
        """获取表数据（分页）"""
        # 获取总行数
        total_rows = self.conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        
        # 构建查询
        offset = (page - 1) * page_size
        query = f"SELECT * FROM {table_name}"
        
        if order_by:
            direction = "DESC" if order_desc else "ASC"
            query += f" ORDER BY {order_by} {direction}"
        
        query += f" LIMIT {page_size} OFFSET {offset}"
        
        # 执行查询
        result = self.conn.execute(query).fetchall()
        columns = self.get_table_columns(table_name)
        
        # 转换为字典列表
        data = []
        for row in result:
            row_dict = {}
            for i, col in enumerate(columns):
                row_dict[col] = row[i]
            data.append(row_dict)
        
        total_pages = (total_rows + page_size - 1) // page_size
        
        return {
            "data": data,
            "total_rows": total_rows,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }
    
    def get_table_stats(self, table_name: str) -> TableStats:
        """获取表的统计信息"""
        # 获取基本信息
        total_rows = self.conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        
        # 获取列信息
        columns_info = self.conn.execute(f"DESCRIBE {table_name}").fetchall()
        total_columns = len(columns_info)
        
        numeric_columns = 0
        text_columns = 0
        column_stats = []
        
        for col_name, col_type, _, _, _, _ in columns_info:
            # 判断数据类型
            is_numeric = any(t in col_type.upper() for t in ['INTEGER', 'BIGINT', 'DOUBLE', 'REAL', 'DECIMAL', 'NUMERIC'])
            
            if is_numeric:
                numeric_columns += 1
            else:
                text_columns += 1
            
            # 获取列统计信息
            null_count = self.conn.execute(f"SELECT COUNT(*) FROM {table_name} WHERE {col_name} IS NULL").fetchone()[0]
            unique_count = self.conn.execute(f"SELECT COUNT(DISTINCT {col_name}) FROM {table_name}").fetchone()[0]
            
            min_value = None
            max_value = None
            avg_value = None
            
            if is_numeric:
                try:
                    min_value = self.conn.execute(f"SELECT MIN({col_name}) FROM {table_name}").fetchone()[0]
                    max_value = self.conn.execute(f"SELECT MAX({col_name}) FROM {table_name}").fetchone()[0]
                    avg_value = self.conn.execute(f"SELECT AVG({col_name}) FROM {table_name}").fetchone()[0]
                except:
                    pass
            
            column_stats.append(ColumnStats(
                name=col_name,
                data_type=col_type,
                null_count=null_count,
                unique_count=unique_count,
                min_value=min_value,
                max_value=max_value,
                avg_value=avg_value
            ))
        
        return TableStats(
            table_name=table_name,
            total_rows=total_rows,
            total_columns=total_columns,
            numeric_columns=numeric_columns,
            text_columns=text_columns,
            columns=column_stats
        )
    
    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """执行SQL查询"""
        # 安全检查：只允许SELECT语句
        query_upper = query.strip().upper()
        if not query_upper.startswith('SELECT'):
            raise ValueError("Only SELECT queries are allowed")
        
        result = self.conn.execute(query).fetchall()
        
        # 获取列名
        description = self.conn.description
        columns = [desc[0] for desc in description]
        
        # 转换为字典列表
        data = []
        for row in result:
            row_dict = {}
            for i, col in enumerate(columns):
                row_dict[col] = row[i]
            data.append(row_dict)
        
        return data
    
    def drop_table(self, table_name: str) -> bool:
        """删除表"""
        try:
            self.conn.execute(f"DROP TABLE IF EXISTS {table_name}")
            return True
        except Exception as e:
            print(f"Error dropping table {table_name}: {str(e)}")
            return False
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()

# 全局DuckDB管理器实例
db_manager = DuckDBManager()