# Fruit Sale Forecast

单门店水果库存预测系统（`FastAPI + SQLite + NumPy + HTML/JS`）。

项目目标：

- 店员可实时录入不同水果销量
- 后台自动存储销售与库存快照
- 使用 NumPy 算法进行每周库存预测
- 在页面直接查看状态、历史记录和预测结果

## 1. 代码框架梳理

### 目录结构

```text
fruit_sale/
├─ app/
│  ├─ main.py            # FastAPI 入口、路由与业务流程
│  ├─ db.py              # SQLite 连接、建表、数据库状态检查
│  ├─ model.py           # NumPy 训练与预测逻辑
│  ├─ templates/
│  │  └─ index.html      # 前端页面结构
│  └─ static/
│     ├─ app.js          # 前端交互与接口调用
│     └─ style.css       # 页面样式
├─ init_db.py            # 手动初始化数据库脚本（可选）
├─ fruit_store.db        # SQLite 数据库文件（运行后生成）
├─ requirements.txt      # Python 依赖
└─ README.md
```

### 模块职责

- `app/main.py`
  - 启动时自动检查数据库：存在则复用，不存在则初始化
  - 提供销售录入、库存录入、训练、预测、查询、状态检查接口
- `app/db.py`
  - 统一管理数据库连接
  - 创建数据表
  - 提供数据库状态信息（文件是否存在、表是否完整）
- `app/model.py`
  - 将历史销售转换为时间序列
  - 训练示例模型（加权移动平均）
  - 输出下周预测值、安全库存、建议备货量
- `app/templates/index.html + app/static/app.js`
  - 实现录入表单、查询按钮、结果渲染与状态提示

## 2. 系统架构图

```mermaid
flowchart LR
    U[店员/用户] --> FE[前端页面<br/>index.html + app.js]

    FE -->|POST /api/sales| BE[FastAPI 后端<br/>main.py]
    FE -->|POST /api/stock| BE
    FE -->|POST /api/train| BE
    FE -->|POST /api/forecast| BE
    FE -->|GET /api/sales| BE
    FE -->|GET /api/stock| BE
    FE -->|GET /api/forecasts| BE
    FE -->|GET /api/status| BE

    BE --> DBL[数据库访问层<br/>db.py]
    BE --> ML[预测算法层<br/>model.py]

    DBL --> SQLITE[(SQLite: fruit_store.db)]
    ML --> BE
```

## 3. 数据流与业务流程图

```mermaid
flowchart TD
    A[系统启动] --> B{数据库是否存在?}
    B -- 否 --> C[自动 init_db 建表]
    B -- 是 --> D[直接使用已有库]
    C --> D
    D --> E[店员录入销售 /api/sales]
    D --> F[店员更新库存 /api/stock]
    E --> G[累计历史数据]
    F --> G
    G --> H[训练模型 /api/train]
    H --> I[每周预测 /api/forecast]
    I --> J[保存 weekly_forecasts]
    J --> K[页面查询与展示]
```

## 4. 数据库 ER 图

```mermaid
erDiagram
    SALES_RECORDS {
      int id PK
      string fruit_name
      float quantity
      string sale_time
    }

    INVENTORY_SNAPSHOTS {
      int id PK
      string fruit_name
      float stock_now
      string record_time
    }

    WEEKLY_FORECASTS {
      int id PK
      string fruit_name
      string week_start
      float predicted_total
      float safety_stock
      float recommended_stock
      float current_stock
      string created_at
    }

    SALES_RECORDS ||--o{ WEEKLY_FORECASTS : "fruit_name"
    INVENTORY_SNAPSHOTS ||--o{ WEEKLY_FORECASTS : "fruit_name"
```

## 5. 运行方式

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

浏览器访问：`http://127.0.0.1:8000`

## 6. 初始化数据库（可选）

如果你想在启动服务前手动检查/初始化数据库：

```bash
python init_db.py
```

## 7. API 总览

- `GET /api/status`：后端与数据库状态检查
- `POST /api/sales`：保存销售记录
- `GET /api/sales`：读取销售记录（支持 `fruit_name/start_time/end_time/limit`）
- `POST /api/stock`：保存库存快照
- `GET /api/stock`：读取库存快照（支持 `fruit_name/start_time/end_time/limit`）
- `POST /api/train`：对指定水果训练模型（示例版）
- `POST /api/forecast`：预测下周库存并写入结果
- `GET /api/forecasts`：读取最近预测结果
