from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta
from bson import ObjectId
from ..database import get_database
from ..models.sales import Sale, SalesCalculation, CreateSaleRequest, SalespersonSummary
from ..config import settings

router = APIRouter(prefix="/sales", tags=["sales"])

@router.post("/", response_model=dict)
async def create_sale(sale_request: CreateSaleRequest):
    """Create a new sale record"""
    db = get_database()
    
    # Get product details
    product = await db.products.find_one({"_id": ObjectId(sale_request.product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Create sale record
    sale_data = {
        "product_id": sale_request.product_id,
        "product_name": product["name"],
        "quantity": sale_request.quantity,
        "unit_price": product["selling_price"],
        "cost_price": product["cost_price"],
        "salesperson_id": sale_request.salesperson_id,
        "salesperson_name": sale_request.salesperson_name,
        "commission_rate": sale_request.commission_rate or settings.DEFAULT_COMMISSION_RATE,
        "sale_date": datetime.now()
    }
    
    result = await db.sales.insert_one(sale_data)
    return {"message": "Sale created successfully", "sale_id": str(result.inserted_id)}

@router.get("/calculations/{sale_id}", response_model=SalesCalculation)
async def get_sale_calculation(sale_id: str):
    """Get detailed calculations for a specific sale"""
    db = get_database()
    
    try:
        sale = await db.sales.find_one({"_id": ObjectId(sale_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid sale ID")
    
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    
    # Perform calculations
    total_sales = sale["quantity"] * sale["unit_price"]
    total_cost = sale["quantity"] * sale["cost_price"]
    gross_profit = total_sales - total_cost
    commission_amount = total_sales * sale["commission_rate"]
    net_profit = gross_profit - commission_amount
    profit_margin = (gross_profit / total_sales) * 100 if total_sales > 0 else 0
    
    return SalesCalculation(
        sale_id=str(sale["_id"]),
        product_name=sale["product_name"],
        quantity=sale["quantity"],
        unit_price=sale["unit_price"],
        total_sales=total_sales,
        cost_price=sale["cost_price"],
        total_cost=total_cost,
        gross_profit=gross_profit,
        commission_rate=sale["commission_rate"],
        commission_amount=commission_amount,
        net_profit=net_profit,
        profit_margin=round(profit_margin, 2)
    )

@router.get("/calculations", response_model=List[SalesCalculation])
async def get_all_sales_calculations(
    limit: int = Query(default=10, le=100),
    skip: int = Query(default=0, ge=0)
):
    """Get calculations for all sales with pagination"""
    db = get_database()
    
    sales_cursor = db.sales.find().skip(skip).limit(limit)
    sales = await sales_cursor.to_list(length=limit)
    
    calculations = []
    for sale in sales:
        total_sales = sale["quantity"] * sale["unit_price"]
        total_cost = sale["quantity"] * sale["cost_price"]
        gross_profit = total_sales - total_cost
        commission_amount = total_sales * sale["commission_rate"]
        net_profit = gross_profit - commission_amount
        profit_margin = (gross_profit / total_sales) * 100 if total_sales > 0 else 0
        
        calculations.append(SalesCalculation(
            sale_id=str(sale["_id"]),
            product_name=sale["product_name"],
            quantity=sale["quantity"],
            unit_price=sale["unit_price"],
            total_sales=total_sales,
            cost_price=sale["cost_price"],
            total_cost=total_cost,
            gross_profit=gross_profit,
            commission_rate=sale["commission_rate"],
            commission_amount=commission_amount,
            net_profit=net_profit,
            profit_margin=round(profit_margin, 2)
        ))
    
    return calculations

@router.get("/salesperson/{salesperson_id}/summary", response_model=SalespersonSummary)
async def get_salesperson_summary(salesperson_id: str):
    """Get sales summary for a specific salesperson"""
    db = get_database()
    
    pipeline = [
        {"$match": {"salesperson_id": salesperson_id}},
        {
            "$group": {
                "_id": "$salesperson_id",
                "salesperson_name": {"$first": "$salesperson_name"},
                "total_sales": {
                    "$sum": {"$multiply": ["$quantity", "$unit_price"]}
                },
                "total_commission": {
                    "$sum": {
                        "$multiply": [
                            {"$multiply": ["$quantity", "$unit_price"]},
                            "$commission_rate"
                        ]
                    }
                },
                "total_gross_profit": {
                    "$sum": {
                        "$subtract": [
                            {"$multiply": ["$quantity", "$unit_price"]},
                            {"$multiply": ["$quantity", "$cost_price"]}
                        ]
                    }
                },
                "sales_count": {"$sum": 1}
            }
        }
    ]
    
    result = await db.sales.aggregate(pipeline).to_list(length=1)
    
    if not result:
        raise HTTPException(status_code=404, detail="Salesperson not found or no sales recorded")
    
    summary = result[0]
    return SalespersonSummary(
        salesperson_id=summary["_id"],
        salesperson_name=summary["salesperson_name"],
        total_sales=round(summary["total_sales"], 2),
        total_commission=round(summary["total_commission"], 2),
        total_gross_profit=round(summary["total_gross_profit"], 2),
        sales_count=summary["sales_count"]
    )

@router.get("/", response_model=List[Sale])
async def get_all_sales(
    limit: int = Query(default=10, le=100),
    skip: int = Query(default=0, ge=0)
):
    """Get all sales records with pagination"""
    db = get_database()
    
    sales_cursor = db.sales.find().skip(skip).limit(limit).sort("sale_date", -1)
    sales = await sales_cursor.to_list(length=limit)
    
    # Convert ObjectId to string for response
    for sale in sales:
        sale["_id"] = str(sale["_id"])
    
    return sales