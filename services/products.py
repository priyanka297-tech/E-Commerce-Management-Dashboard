import json
import os
from pathlib import Path
from typing import List, Dict

from dotenv import load_dotenv


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()

PRODUCT_FILE = os.getenv("PRODUCT_FILE")


# =========================================================
# PRODUCT FILE PATH
# =========================================================

if not PRODUCT_FILE:
    raise ValueError(
        "PRODUCT_FILE is not set in the .env file"
    )


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Convert PRODUCT_FILE into an absolute path
DATA_FILE = PROJECT_ROOT / PRODUCT_FILE


# =========================================================
# LOAD PRODUCTS
# =========================================================

def load_products() -> List[Dict]:
    """
    Load all products from products.json.
    """

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Product file not found: {DATA_FILE}"
        )

    try:
        with open(
            DATA_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError(
                "products.json must contain a list of products"
            )

        return data

    except json.JSONDecodeError as e:

        raise ValueError(
            f"Invalid JSON format in products.json: {e}"
        )


# =========================================================
# GET ALL PRODUCTS
# =========================================================

def get_all_products() -> List[Dict]:
    """
    Return all products.
    """

    return load_products()


# =========================================================
# SAVE PRODUCTS
# =========================================================

def save_product(products: List[Dict]) -> None:
    """
    Save the product list back to products.json.
    """

    # Make sure the parent directory exists
    DATA_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        DATA_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            products,
            file,
            indent=2,
            ensure_ascii=False
        )


# =========================================================
# ADD PRODUCT
# =========================================================

def add_product(product: Dict) -> Dict:
    """
    Add a new product.
    """

    products = get_all_products()

    # Check duplicate SKU
    if any(
        p.get("sku") == product.get("sku")
        for p in products
    ):
        raise ValueError(
            "SKU already exists"
        )

    products.append(product)

    save_product(products)

    return product


# =========================================================
# REMOVE PRODUCT
# =========================================================

def remove_product(product_id: str) -> Dict:
    """
    Delete a product using its ID.
    """

    products = get_all_products()

    for index, product in enumerate(products):

        if product.get("id") == str(product_id):

            deleted = products.pop(index)

            save_product(products)

            return {
                "message": "Product deleted successfully",
                "data": deleted
            }

    # Product was not found
    raise ValueError(
        "Product not found"
    )


# =========================================================
# UPDATE PRODUCT
# =========================================================

def change_product(
    product_id: str,
    update_data: Dict
) -> Dict:
    """
    Update an existing product.
    """

    products = get_all_products()

    for index, product in enumerate(products):

        if product.get("id") == str(product_id):

            # Update only provided fields
            for key, value in update_data.items():

                # Ignore None values
                if value is None:
                    continue

                # Handle nested dictionaries
                if (
                    isinstance(value, dict)
                    and isinstance(
                        product.get(key),
                        dict
                    )
                ):

                    product[key].update(value)

                else:

                    product[key] = value

            products[index] = product

            save_product(products)

            return product

    raise ValueError(
        "Product not found!"
    )