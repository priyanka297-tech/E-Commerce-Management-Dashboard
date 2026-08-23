from datetime import datetime
from typing import Dict

import os
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Path, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from uuid import UUID, uuid4

from .schema.product import Product, ProductUpdate
from .services.products import (
    add_product,
    change_product,
    get_all_products,
    load_products,
    remove_product,
)

load_dotenv()

app = FastAPI(title="E-Commerce Product API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")
PRODUCT_FILE = os.getenv("PRODUCT_FILE")


def common_logic():
    return "Hello There"


@app.get("/", response_model=dict)
def root(dep=Depends(common_logic)):
    return JSONResponse(
        status_code=200,
        content={
            "message": "Welcome to FastAPI.",
            "dependency": dep,
            "base_url": BASE_URL,
            "product_file": PRODUCT_FILE,
        },
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/products", response_model=Dict)
def list_products(
    products=Depends(load_products),
    name: str | None = Query(default=None, min_length=1, max_length=50),
    sort_by_price: bool = Query(default=False),
    order: str = Query(default="asc"),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    if name:
        needle = name.strip().lower()
        products = [
            product
            for product in products
            if needle in product.get("name", "").lower()
        ]

    if sort_by_price:
        products = sorted(
            products,
            key=lambda product: product.get("price", 0),
            reverse=order.lower() == "desc",
        )

    total = len(products)

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": products[offset:offset + limit],
    }


@app.get("/products/{product_id}", response_model=Dict)
def get_product_by_id(product_id: UUID = Path(...)):
    for product in get_all_products():
        if str(product["id"]) == str(product_id):
            return product

    raise HTTPException(status_code=404, detail="Product not found")


@app.post("/products", status_code=201)
def create_product(product: Product):
    product_data = product.model_dump(mode="json")
    product_data["id"] = str(uuid4())
    product_data["created_at"] = datetime.utcnow().isoformat() + "Z"

    try:
        add_product(product_data)
        return product_data
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.delete("/products/{product_id}")
def delete_product(product_id: UUID = Path(...)):
    try:
        return remove_product(str(product_id))
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.put("/products/{product_id}")
def update_product(product_id: UUID, payload: ProductUpdate):
    try:
        return change_product(
            str(product_id),
            payload.model_dump(mode="json", exclude_unset=True),
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))