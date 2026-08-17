from typing import List, Optional

from pydantic import BaseModel


class CartItemPayload(BaseModel):
    product_id: int
    quantity: int = 1


class CartItemUpdate(BaseModel):
    quantity: int


class CheckoutPayload(BaseModel):
    payment_method: str = "cash"


class CartItemRead(BaseModel):
    id: int
    cart_id: int
    product_id: int
    quantity: int
    price_at_time: float

    class Config:
        orm_mode = True


class CartRead(BaseModel):
    id: int
    user_id: int
    items: List[CartItemRead] = []

    class Config:
        orm_mode = True


class OrderItemRead(BaseModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: float

    class Config:
        orm_mode = True


class OrderRead(BaseModel):
    id: int
    user_id: int
    total_amount: float
    status: str
    items: List[OrderItemRead] = []

    class Config:
        orm_mode = True


class PaymentRead(BaseModel):
    id: int
    order_id: int
    amount: float
    payment_method: str
    status: str

    class Config:
        orm_mode = True
