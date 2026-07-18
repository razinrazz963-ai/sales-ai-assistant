from fastapi import FastAPI, UploadFile, File, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import pandas as pd
from sqlalchemy import func
from ai import ask_gemini

import models
from database import engine, Base, get_db

app = FastAPI(title="Sales Intelligence API")

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "Sales Intelligence API is running!"}


@app.post("/upload")
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    df = pd.read_csv(file.file)

    print("CSV Rows:", len(df))

    db.query(models.Sale).delete()

    count = 0

    for _, row in df.iterrows():
        sale = models.Sale(
            order_id=row["order_id"],
            order_date=datetime.strptime(row["order_date"], "%Y-%m-%d").date(),
            customer_name=row["customer_name"],
            customer_city=row["customer_city"],
            product_name=row["product_name"],
            product_category=row["product_category"],
            quantity=int(row["quantity"]),
            unit_price=float(row["unit_price"]),
            total_amount=float(row["total_amount"]),
            sales_person=row["sales_person"],
            payment_method=row["payment_method"]
        )

        db.add(sale)
        count += 1

    print("Inserted:", count)

    db.commit()

    print("Commit Successful")

    return {
        "message": "CSV imported successfully",
        "rows": count
    }
    

@app.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):

    total_revenue = db.query(func.sum(models.Sale.total_amount)).scalar()

    total_orders = db.query(models.Sale).count()

    total_customers = db.query(
        models.Sale.customer_name
    ).distinct().count()

    total_products = db.query(
        models.Sale.product_name
    ).distinct().count()

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "total_customers": total_customers,
        "total_products": total_products
    }
    
    
@app.get("/top-customers")
def top_customers(db: Session = Depends(get_db)):

    customers = (
        db.query(
            models.Sale.customer_name,
            func.sum(models.Sale.total_amount).label("total_sales")
        )
        .group_by(models.Sale.customer_name)
        .order_by(func.sum(models.Sale.total_amount).desc())
        .limit(5)
        .all()
    )

    result = []

    for customer in customers:
        result.append({
            "customer_name": customer.customer_name,
            "total_sales": customer.total_sales
        })

    return result
  
@app.get("/top-products")
def top_products(db: Session = Depends(get_db)):

    products = (
        db.query(
            models.Sale.product_name,
            func.sum(models.Sale.quantity).label("total_quantity")
        )
        .group_by(models.Sale.product_name)
        .order_by(func.sum(models.Sale.quantity).desc())
        .limit(5)
        .all()
    )

    result = []

    for product in products:
        result.append({
            "product_name": product.product_name,
            "total_quantity": product.total_quantity
        })

    return result
  
@app.get("/monthly-sales")
def monthly_sales(db: Session = Depends(get_db)):

    sales = (
        db.query(
            func.strftime("%Y-%m", models.Sale.order_date).label("month"),
            func.sum(models.Sale.total_amount).label("total_sales")
        )
        .group_by("month")
        .order_by("month")
        .all()
    )

    result = []

    for row in sales:
        result.append({
            "month": row.month,
            "total_sales": row.total_sales
        })

    return result
  
@app.get("/sales-by-category")
def sales_by_category(db: Session = Depends(get_db)):

    categories = (
        db.query(
            models.Sale.product_category,
            func.sum(models.Sale.total_amount).label("total_sales")
        )
        .group_by(models.Sale.product_category)
        .order_by(func.sum(models.Sale.total_amount).desc())
        .all()
    )

    result = []

    for category in categories:
        result.append({
            "category": category.product_category,
            "total_sales": category.total_sales
        })

    return result
  
@app.get("/payment-methods")
def payment_methods(db: Session = Depends(get_db)):

    payments = (
        db.query(
            models.Sale.payment_method,
            func.sum(models.Sale.total_amount).label("total_sales")
        )
        .group_by(models.Sale.payment_method)
        .order_by(func.sum(models.Sale.total_amount).desc())
        .all()
    )

    result = []

    for payment in payments:
        result.append({
            "payment_method": payment.payment_method,
            "total_sales": payment.total_sales
        })

    return result
  
@app.get("/monthly-growth")
def monthly_growth(db: Session = Depends(get_db)):

    sales = (
        db.query(
            func.strftime("%Y-%m", models.Sale.order_date).label("month"),
            func.sum(models.Sale.total_amount).label("total_sales")
        )
        .group_by("month")
        .order_by("month")
        .all()
    )

    if len(sales) < 2:
        return {"message": "Not enough data"}

    previous = sales[-2]
    current = sales[-1]

    growth = (
        (current.total_sales - previous.total_sales)
        / previous.total_sales
    ) * 100

    return {
        "previous_month": previous.month,
        "previous_sales": previous.total_sales,
        "current_month": current.month,
        "current_sales": current.total_sales,
        "growth_percentage": round(growth, 2)
    }
    
@app.post("/ai-summary")
def ai_summary(db: Session = Depends(get_db)):

    total_revenue = db.query(func.sum(models.Sale.total_amount)).scalar()
    total_orders = db.query(models.Sale).count()

    top_customer = (
        db.query(
            models.Sale.customer_name,
            func.sum(models.Sale.total_amount).label("sales")
        )
        .group_by(models.Sale.customer_name)
        .order_by(func.sum(models.Sale.total_amount).desc())
        .first()
    )

    top_product = (
        db.query(
            models.Sale.product_name,
            func.sum(models.Sale.quantity).label("qty")
        )
        .group_by(models.Sale.product_name)
        .order_by(func.sum(models.Sale.quantity).desc())
        .first()
    )

    prompt = f"""
You are a senior business analyst.

Analyze the sales data below and respond in plain English.

Keep the response under 200 words.

Include:
1. Overall sales performance
2. Top customer
3. Best-selling product
4. Sales growth
5. Three short business recommendations

Sales Data:
Total Revenue: {total_revenue}
Total Orders: {total_orders}
Top Customer: {top_customer.customer_name}
Top Product: {top_product.product_name}
"""

    summary = ask_gemini(prompt)

    return {
        "summary": summary
    }