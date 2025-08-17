# 文件查看和分析系统

一个基于 FastAPI + Vue 3 的现代化文件数据查看和分析平台，支持多种文件格式的上传、数据查看、统计分析和可视化展示。

## 🚀 项目特性

### 核心功能
- **文件上传**: 支持 CSV、Excel (.xlsx/.xls)、JSON 格式文件上传
- **数据查看**: 分页展示表格数据，支持数据刷新和导出
- **数据分析**: 提供基本统计信息、列级分析和数据筛选功能
- **可视化分析**: 支持柱状图、折线图、散点图、饼图等多种图表类型
- **拖拽配置**: 直观的拖拽式图表配置界面

### 技术亮点
- **现代化技术栈**: FastAPI + Vue 3 + DuckDB
- **响应式设计**: 基于 Element Plus 的现代化 UI
- **高性能数据处理**: DuckDB 提供快速的数据查询和分析
- **类型安全**: TypeScript 支持和完整的类型定义
- **模块化架构**: 清晰的前后端分离设计

## 🛠 技术栈

### 后端
- **FastAPI**: 现代化的 Python Web 框架
- **DuckDB**: 高性能的嵌入式分析数据库
- **Pandas**: 数据处理和分析库
- **uvicorn**: ASGI 服务器
- **uv**: 现代化的 Python 包管理工具

### 前端
- **Vue 3**: 渐进式 JavaScript 框架
- **Element Plus**: Vue 3 UI 组件库
- **ECharts**: 强大的数据可视化库
- **Pinia**: Vue 3 状态管理库
- **Vite**: 快速的前端构建工具
- **Axios**: HTTP 客户端库

## 📁 项目结构

```
file-view/
├── README.md                 # 项目说明文档
├── backend/                  # 后端 FastAPI 项目
│   ├── main.py              # 主应用文件
│   ├── pyproject.toml       # Python 项目配置
│   ├── uv.lock             # 依赖锁定文件
│   ├── data/               # 数据存储目录
│   └── .venv/              # 虚拟环境
└── frontend/                # 前端 Vue 3 项目
    ├── index.html          # 入口 HTML 文件
    ├── package.json        # Node.js 项目配置
    ├── vite.config.js      # Vite 配置文件
    └── src/                # 源代码目录
        ├── App.vue         # 根组件
        ├── main.js         # 入口文件
        ├── router/         # 路由配置
        ├── services/       # API 服务
        ├── stores/         # 状态管理
        └── views/          # 页面组件
            ├── FileUpload.vue      # 文件上传页面
            ├── DataView.vue        # 数据查看页面
            ├── DataAnalysis.vue    # 数据分析页面
            └── Visualization.vue   # 可视化分析页面
```

## 🚀 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- uv (Python 包管理器)
- npm 或 yarn

### 安装和运行

#### 1. 克隆项目
```bash
git clone <repository-url>
cd file-view
```

#### 2. 启动后端服务
```bash
cd backend
# 安装依赖
uv sync
# 启动服务
uv run python main.py
```
后端服务将在 `http://localhost:8000` 启动

#### 3. 启动前端服务
```bash
cd frontend
# 安装依赖
npm install
# 启动开发服务器
npm run dev
```
前端服务将在 `http://localhost:5173` 启动

#### 4. 访问应用
打开浏览器访问 `http://localhost:5173` 即可使用系统

## 📖 功能说明

### 1. 文件上传
- 支持拖拽上传或点击选择文件
- 文件格式：CSV、Excel (.xlsx/.xls)、JSON
- 文件大小限制：50MB
- 自动数据类型检测和转换
- 上传进度显示和错误处理

### 2. 数据查看
- 分页展示表格数据（默认每页 50 条）
- 支持表格排序和筛选
- 数据刷新和实时更新
- 响应式表格设计，适配不同屏幕尺寸

### 3. 数据分析
- **基本统计信息**：总行数、总列数、数值列数、文本列数
- **列级分析**：数据类型、空值统计、唯一值数量、最值、平均值
- **数据筛选**：支持等于、不等于、大于、小于、包含等操作符
- **筛选结果**：限制显示前 100 条记录，避免性能问题

### 4. 可视化分析
- **图表类型**：柱状图、折线图、散点图、饼图
- **拖拽配置**：直观的字段拖拽到 X 轴和 Y 轴
- **数据聚合**：求和、平均值、计数、最大值、最小值
- **图表交互**：点击事件、缩放、数据标签
- **图表导出**：支持 PNG 格式下载

## 🔧 API 接口

### 文件上传
- `POST /api/upload` - 上传文件

### 数据查询
- `GET /api/tables` - 获取所有表列表
- `GET /api/tables/{table_name}/data` - 获取表数据（分页）
- `GET /api/tables/{table_name}/stats` - 获取表统计信息
- `POST /api/tables/{table_name}/query` - 执行 SQL 查询

### API 文档
启动后端服务后，访问 `http://localhost:8000/docs` 查看完整的 API 文档

## 🎯 开发亮点

### 1. 现代化开发体验
- 使用 uv 作为 Python 包管理器，提供更快的依赖安装
- Vite 提供极速的前端开发体验
- 热重载支持，开发效率高

### 2. 高性能数据处理
- DuckDB 提供接近内存数据库的查询性能
- 支持大文件处理和复杂数据分析
- 分页加载避免前端性能问题

### 3. 用户体验优化
- 响应式设计，支持移动端访问
- 拖拽上传，操作直观
- 加载状态和错误提示完善
- 图表交互丰富，支持多种操作

### 4. 代码质量
- 模块化架构，代码组织清晰
- 完整的错误处理机制
- 类型安全和代码规范

## 🔮 未来规划

- [ ] 支持更多文件格式（Parquet、TSV 等）
- [ ] 添加数据导出功能
- [ ] 实现用户权限管理
- [ ] 支持数据库连接（MySQL、PostgreSQL 等）
- [ ] 添加更多图表类型和配置选项
- [ ] 实现数据缓存和性能优化
- [ ] 添加单元测试和集成测试

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目！

---

**开发时间**: 2024年
**技术栈**: FastAPI + Vue 3 + DuckDB + Element Plus + ECharts
**特色**: 现代化、高性能、用户友好的数据分析平台

