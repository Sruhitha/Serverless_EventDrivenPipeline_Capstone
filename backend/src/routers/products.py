from typing import List

from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from database import ProductORM, get_db
from models.products import Product, UpdateProduct


router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/", response_model=List[Product])
async def get_products(db: Session = Depends(get_db)):
    products = db.query(ProductORM).all()
    return products


@router.get("/{id}", response_model=Product)
async def get_product(id: int, db: Session = Depends(get_db)):
    product = db.query(ProductORM).filter(ProductORM.id == id).first()
    if product is not None:
        return product
    raise HTTPException(status_code=404, detail=f"Product {id} not found")


@router.post("/", response_model=Product, response_description="Create a Product")
async def create_product(product: Product = Body(...), db: Session = Depends(get_db)):
    db_product = ProductORM(**product.dict(exclude={"id", "created_at", "updated_at"}))
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.put("/{id}")
async def update_product(id: int, product: UpdateProduct = Body(...), db: Session = Depends(get_db)):
    existing_product = db.query(ProductORM).filter(ProductORM.id == id).first()
    if existing_product is None:
        raise HTTPException(status_code=404, detail=f"Product {id} not found")

    update_data = product.dict(exclude_unset=True)
    if not update_data:
        return existing_product

    for key, value in update_data.items():
        setattr(existing_product, key, value)

    db.commit()
    db.refresh(existing_product)
    return existing_product


@router.delete("/{id}")
async def delete_product(id: int, db: Session = Depends(get_db)):
    product = db.query(ProductORM).filter(ProductORM.id == id).first()
    if product is None:
        raise HTTPException(status_code=404, detail=f"Product {id} not found")

    db.delete(product)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
