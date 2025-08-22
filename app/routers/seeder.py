from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
import random
from bson import ObjectId
from ..database import get_database

router = APIRouter(prefix="/seeder", tags=["seeder"])

@router.post("/products")
async def seed_products():
    """Seed the database with sample products"""
    db = get_database()
    
    # Clear existing products
    await db.products.delete_many({})
    
    sample_products = [
        {
            "name": "Laptop Pro 15",
            "cost_price": 800.00,
            "selling_price": 1200.00,
            "category": "Electronics"
        },
        {
            "name": "Wireless Mouse",
            "cost_price": 15.00,
            "selling_price": 25.00,
            "category": "Electronics"
        },
        {
            "name": "Office Chair",
            "cost_price": 120.00,
            "selling_price": 180.00,
            "category": "Furniture"
        },
        {
            "name": "Smartphone X",
            "cost_price": 400.00,
            "selling_price": 600.00,
            "category": "Electronics"
        },
        {
            "name": "Coffee Maker",
            "cost_price": 60.00,
            "selling_price": 95.00,
            "category": "Appliances"
        },
        {
            "name": "Desk Lamp",
            "cost_price": 20.00,
            "selling_price": 35.00,
            "category": "Furniture"
        },
        {
            "name": "Bluetooth Speaker",
            "cost_price": 45.00,
            "selling_price": 75.00,
            "category": "Electronics"
        },
        {
            "name": "Water Bottle",
            "cost_price": 8.00,
            "selling_price": 15.00,
            "category": "Accessories"
        },
        {
            "name": "Gaming Keyboard",
            "cost_price": 70.00,
            "selling_price": 110.00,
            "category": "Electronics"
        },
        {
            "name": "Book Shelf",
            "cost_price": 90.00,
            "selling_price": 140.00,
            "category": "Furniture"
        }
    ]
    
    result = await db.products.insert_many(sample_products)
    
    return {
        "message": "Products seeded successfully",
        "count": len(result.inserted_ids),
        "product_ids": [str(id) for id in result.inserted_ids]
    }

@router.post("/sales")
async def seed_sales():
    """Seed the database with sample sales data"""
    db = get_database()
    
    # First, get all products
    products = await db.products.find().to_list(length=None)
    if not products:
        raise HTTPException(status_code=400, detail="No products found. Please seed products first.")
    
    # Clear existing sales
    await db.sales.delete_many({})
    
    # Sample salespersons
    salespersons = [
        {"id": "SP001", "name": "John Doe"},
        {"id": "SP002", "name": "Jane Smith"},
        {"id": "SP003", "name": "Mike Johnson"},
        {"id": "SP004", "name": "Sarah Wilson"},
        {"id": "SP005", "name": "David Brown"}
    ]
    
    sample_sales = []
    
    # Generate 50 random sales over the past 30 days
    for i in range(50):
        product = random.choice(products)
        salesperson = random.choice(salespersons)
        
        # Random date in the past 30 days
        days_ago = random.randint(0, 30)
        sale_date = datetime.now() - timedelta(days=days_ago)
        
        sale = {
            "product_id": str(product["_id"]),
            "product_name": product["name"],
            "quantity": random.randint(1, 5),
            "unit_price": product["selling_price"],
            "cost_price": product["cost_price"],
            "salesperson_id": salesperson["id"],
            "salesperson_name": salesperson["name"],
            "commission_rate": random.choice([0.08, 0.10, 0.12, 0.15]),  # 8%, 10%, 12%, 15%
            "sale_date": sale_date
        }
        sample_sales.append(sale)
    
    result = await db.sales.insert_many(sample_sales)
    
    return {
        "message": "Sales data seeded successfully",
        "count": len(result.inserted_ids),
        "sale_ids": [str(id) for id in result.inserted_ids]
    }

@router.post("/all")
async def seed_all_data():
    """Seed both products and sales data"""
    # First seed products
    product_result = await seed_products()
    
    # Then seed sales
    sales_result = await seed_sales()
    
    return {
        "message": "All data seeded successfully",
        "products": product_result,
        "sales": sales_result
    }

@router.delete("/clear")
async def clear_all_data():
    """Clear all data from the database"""
    db = get_database()
    
    products_deleted = await db.products.delete_many({})
    sales_deleted = await db.sales.delete_many({})
    
    return {
        "message": "All data cleared successfully",
        "products_deleted": products_deleted.deleted_count,
        "sales_deleted": sales_deleted.deleted_count
    }

@router.get("/status")
async def get_seeder_status():
    """Get current database status"""
    db = get_database()
    
    products_count = await db.products.count_documents({})
    sales_count = await db.sales.count_documents({})
    
    return {
        "products_count": products_count,
        "sales_count": sales_count,
        "database_name": db.name
    }