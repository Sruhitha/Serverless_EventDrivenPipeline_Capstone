from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import CartItemORM, CartORM, OrderItemORM, OrderORM, PaymentORM, ProductORM, get_db
from models.commerce import CartItemPayload, CartItemRead, CartRead, CheckoutPayload, OrderRead, PaymentRead

router = APIRouter(prefix="/commerce", tags=["Commerce"])


def get_or_create_cart(user_id: int, db: Session):
    cart = db.query(CartORM).filter(CartORM.user_id == user_id).first()
    if cart is None:
        cart = CartORM(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


@router.get("/cart/{user_id}", response_model=CartRead)
async def get_cart(user_id: int, db: Session = Depends(get_db)):
    cart = db.query(CartORM).filter(CartORM.user_id == user_id).first()
    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")

    return CartRead(
        id=cart.id,
        user_id=cart.user_id,
        items=[
            CartItemRead(
                id=item.id,
                cart_id=item.cart_id,
                product_id=item.product_id,
                quantity=item.quantity,
                price_at_time=item.price_at_time,
            )
            for item in cart.items
        ],
    )


@router.post("/cart/{user_id}/items", response_model=CartItemRead, status_code=status.HTTP_201_CREATED)
async def add_to_cart(user_id: int, payload: CartItemPayload, db: Session = Depends(get_db)):
    product = db.query(ProductORM).filter(ProductORM.id == payload.product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    cart = get_or_create_cart(user_id, db)

    cart_item = db.query(CartItemORM).filter(
        CartItemORM.cart_id == cart.id,
        CartItemORM.product_id == payload.product_id,
    ).first()

    if cart_item is None:
        cart_item = CartItemORM(
            cart_id=cart.id,
            product_id=payload.product_id,
            quantity=payload.quantity,
            price_at_time=product.price,
        )
        db.add(cart_item)
    else:
        cart_item.quantity += payload.quantity
        cart_item.price_at_time = product.price

    db.commit()
    db.refresh(cart_item)
    return cart_item


@router.put("/cart/{user_id}/items/{item_id}")
async def update_cart_item(user_id: int, item_id: int, quantity: int, db: Session = Depends(get_db)):
    cart = db.query(CartORM).filter(CartORM.user_id == user_id).first()
    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")

    cart_item = db.query(CartItemORM).filter(CartItemORM.id == item_id, CartItemORM.cart_id == cart.id).first()
    if cart_item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")

    if quantity <= 0:
        db.delete(cart_item)
    else:
        cart_item.quantity = quantity

    db.commit()
    return {"status": "updated"}


@router.delete("/cart/{user_id}/items/{item_id}")
async def remove_cart_item(user_id: int, item_id: int, db: Session = Depends(get_db)):
    cart = db.query(CartORM).filter(CartORM.user_id == user_id).first()
    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")

    cart_item = db.query(CartItemORM).filter(CartItemORM.id == item_id, CartItemORM.cart_id == cart.id).first()
    if cart_item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")

    db.delete(cart_item)
    db.commit()
    return {"status": "deleted"}


@router.post("/checkout/{user_id}", response_model=OrderRead)
async def checkout(user_id: int, payload: CheckoutPayload, db: Session = Depends(get_db)):
    cart = db.query(CartORM).filter(CartORM.user_id == user_id).first()
    if cart is None or not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    cart_items = list(cart.items)
    total_amount = sum(item.quantity * item.price_at_time for item in cart_items)

    try:
        order = OrderORM(user_id=user_id, total_amount=total_amount, status="paid")
        db.add(order)
        db.flush()

        for item in cart_items:
            db.add(
                OrderItemORM(
                    order_id=order.id,
                    product_id=item.product_id,
                    quantity=item.quantity,
                    unit_price=item.price_at_time,
                )
            )

        # Simulated payment flow for local benchmark testing; no external gateway is used.
        db.add(
            PaymentORM(
                order_id=order.id,
                amount=total_amount,
                payment_method=payload.payment_method,
                status="success",
            )
        )

        db.delete(cart)
        db.commit()
        db.refresh(order)

        return OrderRead(
            id=order.id,
            user_id=order.user_id,
            total_amount=order.total_amount,
            status=order.status,
            items=[
                {
                    "id": item.id,
                    "order_id": item.order_id,
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                }
                for item in order.items
            ],
        )
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Checkout failed: {str(exc)}") from exc


@router.get("/orders/{user_id}", response_model=List[OrderRead])
async def get_orders_by_user(user_id: int, db: Session = Depends(get_db)):
    orders = db.query(OrderORM).filter(OrderORM.user_id == user_id).all()
    return [
        OrderRead(
            id=order.id,
            user_id=order.user_id,
            total_amount=order.total_amount,
            status=order.status,
            items=[
                {
                    "id": item.id,
                    "order_id": item.order_id,
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                }
                for item in order.items
            ],
        )
        for order in orders
    ]


@router.get("/orders/{user_id}/{order_id}", response_model=OrderRead)
async def get_order_detail(user_id: int, order_id: int, db: Session = Depends(get_db)):
    order = db.query(OrderORM).filter(OrderORM.user_id == user_id, OrderORM.id == order_id).first()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    return OrderRead(
        id=order.id,
        user_id=order.user_id,
        total_amount=order.total_amount,
        status=order.status,
        items=[
            {
                "id": item.id,
                "order_id": item.order_id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "unit_price": item.unit_price,
            }
            for item in order.items
        ],
    )


@router.get("/payments/{user_id}", response_model=List[PaymentRead])
async def get_payments(user_id: int, db: Session = Depends(get_db)):
    orders = db.query(OrderORM).filter(OrderORM.user_id == user_id).all()
    payment_rows = []
    for order in orders:
        payment_rows.extend(order.payments)
    return payment_rows
