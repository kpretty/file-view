from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import duckdb
import pandas as pd
import io
import json
from typing import List, Dict, Any
import os
from pathlib import Path

app = FastAPI(title="File View API", description="数据文件查看和分析API")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # Vue开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建数据目录
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# DuckDB连接
conn = duckdb.connect(":memory:")

@app.get("/")
async def root():
    return {"message": "File View API is running"}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传文件并加载到DuckDB"""
    try:
        # 读取文件内容
        content = await file.read()
        
        # 根据文件类型处理
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
        elif file.filename.endswith('.json'):
            data = json.loads(content.decode('utf-8'))
            df = pd.json_normalize(data)
        else:
            raise HTTPException(status_code=400, detail="不支持的文件格式")
        
        # 将数据加载到DuckDB
        table_name = file.filename.split('.')[0]
        conn.register(table_name, df)
        
        # 获取基本信息
        info = {
            "filename": file.filename,
            "table_name": table_name,
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": df.columns.tolist(),
            "column_types": df.dtypes.astype(str).to_dict()
        }
        
        return JSONResponse(content=info)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件处理错误: {str(e)}")

@app.get("/tables")
async def get_tables():
    """获取所有已加载的表"""
    try:
        result = conn.execute("SHOW TABLES").fetchall()
        tables = [row[0] for row in result]
        return {"tables": tables}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取表列表错误: {str(e)}")

@app.get("/api/tables/{table_name}/data")
async def get_table_data(
    table_name: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=1000)
):
    """获取表数据（分页）"""
    try:
        offset = (page - 1) * page_size
        
        # 获取总行数
        count_query = f"SELECT COUNT(*) as total FROM {table_name}"
        total_result = conn.execute(count_query).fetchone()
        total = total_result[0] if total_result else 0
        
        # 获取分页数据
        data_query = f"SELECT * FROM {table_name} LIMIT {page_size} OFFSET {offset}"
        result = conn.execute(data_query).fetchall()
        
        # 获取列名
        columns = [desc[0] for desc in conn.description]
        
        # 转换为字典列表
        data = [dict(zip(columns, row)) for row in result]
        
        return {
            "data": data,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
            "columns": columns
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取表数据失败: {str(e)}")

@app.get("/api/tables/{table_name}/stats")
async def get_table_stats(table_name: str):
    """获取表统计信息"""
    try:
        # 获取基本信息
        count_query = f"SELECT COUNT(*) as total FROM {table_name}"
        total_result = conn.execute(count_query).fetchone()
        total_rows = total_result[0] if total_result else 0
        
        # 获取列信息
        columns_query = f"SELECT * FROM {table_name} LIMIT 1"
        conn.execute(columns_query)
        columns = [desc[0] for desc in conn.description]
        total_columns = len(columns)
        
        # 分析每列的数据类型和统计信息
        column_stats = []
        numeric_columns = 0
        text_columns = 0
        
        for column in columns:
            # 获取列的基本统计
            stats = {
                "name": column,
                "type": "unknown",
                "null_count": 0,
                "unique_count": 0,
                "min_value": None,
                "max_value": None,
                "avg_value": None
            }
            
            # 检查空值
            null_query = f"SELECT COUNT(*) FROM {table_name} WHERE {column} IS NULL"
            null_result = conn.execute(null_query).fetchone()
            stats["null_count"] = null_result[0] if null_result else 0
            
            # 检查唯一值数量
            unique_query = f"SELECT COUNT(DISTINCT {column}) FROM {table_name}"
            unique_result = conn.execute(unique_query).fetchone()
            stats["unique_count"] = unique_result[0] if unique_result else 0
            
            # 尝试获取数值统计（如果是数值列）
            try:
                numeric_query = f"SELECT MIN({column}), MAX({column}), AVG({column}) FROM {table_name} WHERE {column} IS NOT NULL"
                numeric_result = conn.execute(numeric_query).fetchone()
                if numeric_result and numeric_result[0] is not None:
                    stats["type"] = "numeric"
                    stats["min_value"] = numeric_result[0]
                    stats["max_value"] = numeric_result[1]
                    stats["avg_value"] = round(numeric_result[2], 2) if numeric_result[2] else None
                    numeric_columns += 1
                else:
                    stats["type"] = "text"
                    text_columns += 1
            except:
                stats["type"] = "text"
                text_columns += 1
            
            column_stats.append(stats)
        
        return {
            "total_rows": total_rows,
            "total_columns": total_columns,
            "numeric_columns": numeric_columns,
            "text_columns": text_columns,
            "column_stats": column_stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取表统计信息失败: {str(e)}")

@app.post("/api/tables/{table_name}/query")
async def query_table(table_name: str, query_data: dict):
    """执行SQL查询"""
    try:
        sql = query_data.get("sql", "")
        if not sql:
            raise HTTPException(status_code=400, detail="SQL查询不能为空")
        
        # 安全检查：只允许SELECT语句
        sql_upper = sql.upper().strip()
        if not sql_upper.startswith("SELECT"):
            raise HTTPException(status_code=400, detail="只允许SELECT查询")
        
        # 执行查询
        result = conn.execute(sql).fetchall()
        
        # 获取列名
        columns = [desc[0] for desc in conn.description]
        data = [dict(zip(columns, row)) for row in result]
        
        return {
            "data": data,
            "columns": columns,
            "total": len(data)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询执行失败: {str(e)}")

@app.get("/data/{table_name}")
async def get_data(table_name: str, limit: int = 100, offset: int = 0):
    """获取表数据"""
    try:
        # 获取总行数
        total_result = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()
        total = total_result[0] if total_result else 0
        
        # 获取分页数据
        result = conn.execute(f"SELECT * FROM {table_name} LIMIT {limit} OFFSET {offset}").fetchall()
        columns = [desc[0] for desc in conn.description]
        
        data = [dict(zip(columns, row)) for row in result]
        
        return {
            "data": data,
            "total": total,
            "columns": columns,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取数据错误: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)