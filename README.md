# Fruit Sale Forecast

单门店水果库存预测最小框架（FastAPI + SQLite + NumPy + 简单前端）。

## 功能

- 录入实时销售数据
- 记录当前库存快照
- 先训练模型，再做下周预测
- 展示最近预测记录

## 运行

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

浏览器打开 `http://127.0.0.1:8000`

## API

- `POST /api/sales`：保存销售
- `POST /api/stock`：保存库存快照
- `POST /api/train`：对某种水果训练模型（示例版）
- `POST /api/forecast`：预测下周库存并写入记录
- `GET /api/forecasts`：查看最近预测结果
# Fruit Store Forecast System

这是一个用于单门店水果销售场景的最小可运行系统：

- 店员实时录入销售数据
- 保存当前库存快照
- 每周运行下周库存预测

## 系统框架图

```mermaid
flowchart LR
    A[店员/用户<br/>浏览器页面] --> B[前端页面<br/>index.html + app.js]
    B -->|POST 销售数据| C[/api/sales]
    B -->|POST 库存快照| D[/api/stock]
    B -->|POST 下周预测| E[/api/forecast]
    B -->|GET 历史预测| F[/api/forecasts]

    subgraph Backend[FastAPI 后端]
      C --> G[main.py]
      D --> G
      E --> G
      F --> G
      G --> H[model.py<br/>NumPy 预测算法]
      G --> I[db.py<br/>数据库访问层]
    end

    subgraph DB[SQLite 数据库 fruit_store.db]
      J[(sales_records<br/>销售流水)]
      K[(inventory_snapshots<br/>库存快照)]
      L[(weekly_forecasts<br/>每周预测结果)]
    end

    I --> J
    I --> K
    I --> L
    H --> G
    G --> I
```

## 每周滚动预测流程图

```mermaid
flowchart TD
    A[第0阶段: 导入几周历史数据] --> B[训练初始模型]
    B --> C[门店日常营业]
    C --> D[每笔销售录入 /api/sales]
    C --> E[更新库存快照 /api/stock]
    D --> F[累计一周数据]
    E --> F
    F --> G[周末运行 /api/forecast]
    G --> H[输出下周预测销量]
    H --> I[计算建议备货量]
    I --> C
```

## 数据库 ER 图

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
      float recommended_stock
      float safety_stock
      float current_stock
      string created_at
    }

    SALES_RECORDS ||--o{ WEEKLY_FORECASTS : "fruit_name"
    INVENTORY_SNAPSHOTS ||--o{ WEEKLY_FORECASTS : "fruit_name"
```

## 运行方式

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 启动服务

```bash
uvicorn app.main:app --reload
```

3. 打开页面

访问 `http://127.0.0.1:8000`
