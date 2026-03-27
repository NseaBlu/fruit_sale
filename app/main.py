from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Form, HTTPException
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.db import get_conn, init_db
from app.model import predict_next_week, train_model


app = FastAPI(title="Fruit Store Forecast")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


class SaleInput(BaseModel):
    fruit_name: str = Field(min_length=1, max_length=50)
    quantity: float = Field(ge=0)
    sale_time: Optional[str] = None


class StockInput(BaseModel):
    fruit_name: str = Field(min_length=1, max_length=50)
    stock_now: float = Field(ge=0)
    record_time: Optional[str] = None


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/sales")
def create_sale(payload: SaleInput):
    sale_time = payload.sale_time or datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO sales_records (fruit_name, quantity, sale_time)
            VALUES (?, ?, ?)
            """,
            (payload.fruit_name.strip(), payload.quantity, sale_time),
        )
    return {"message": "sale saved", "sale_time": sale_time}


@app.post("/api/stock")
def save_stock(payload: StockInput):
    record_time = payload.record_time or datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO inventory_snapshots (fruit_name, stock_now, record_time)
            VALUES (?, ?, ?)
            """,
            (payload.fruit_name.strip(), payload.stock_now, record_time),
        )
    return {"message": "stock saved", "record_time": record_time}


@app.post("/api/train")
def train(fruit_name: str = Form(...)):
    fruit_name = fruit_name.strip()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT fruit_name, quantity, sale_time
            FROM sales_records
            WHERE fruit_name = ?
            ORDER BY sale_time ASC
            """,
            (fruit_name,),
        ).fetchall()

    model_info = train_model([dict(r) for r in rows])
    return {"fruit_name": fruit_name, "model_info": model_info}


@app.post("/api/forecast")
def forecast(fruit_name: str = Form(...), week_start: Optional[str] = Form(None)):
    fruit_name = fruit_name.strip()
    week_start = week_start or datetime.now().date().isoformat()

    with get_conn() as conn:
        sales = conn.execute(
            """
            SELECT fruit_name, quantity, sale_time
            FROM sales_records
            WHERE fruit_name = ?
            ORDER BY sale_time ASC
            """,
            (fruit_name,),
        ).fetchall()
        stock_row = conn.execute(
            """
            SELECT stock_now
            FROM inventory_snapshots
            WHERE fruit_name = ?
            ORDER BY record_time DESC
            LIMIT 1
            """,
            (fruit_name,),
        ).fetchone()

        current_stock = float(stock_row["stock_now"]) if stock_row else 0.0
        result = predict_next_week([dict(r) for r in sales], current_stock=current_stock)

        created_at = datetime.now().isoformat(timespec="seconds")
        conn.execute(
            """
            INSERT INTO weekly_forecasts (
                fruit_name, week_start, predicted_total, safety_stock,
                recommended_stock, current_stock, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                fruit_name,
                week_start,
                result["predicted_total"],
                result["safety_stock"],
                result["recommended_stock"],
                current_stock,
                created_at,
            ),
        )

    return {
        "fruit_name": fruit_name,
        "week_start": week_start,
        "current_stock": current_stock,
        **result,
    }


@app.get("/api/forecasts")
def list_forecasts(limit: int = 20):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 100")

    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT fruit_name, week_start, predicted_total, safety_stock,
                   recommended_stock, current_stock, created_at
            FROM weekly_forecasts
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return JSONResponse([dict(r) for r in rows])
