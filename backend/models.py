from sqlalchemy import Column, Integer, String, Float, Date
from database import Base

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String, unique=True)
    order_date = Column(Date)
    customer_name = Column(String)
    customer_city = Column(String)
    product_name = Column(String)
    product_category = Column(String)
    quantity = Column(Integer)
    unit_price = Column(Float)
    total_amount = Column(Float)
    sales_person = Column(String)
    payment_method = Column(String)