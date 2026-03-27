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
