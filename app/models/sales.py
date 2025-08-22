from pydantic import BaseModel, Field, ConfigDict
from pydantic_core import CoreSchema, core_schema
from typing import Optional, List, Any
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(
        cls, _source_type: Any, _handler: Any
    ) -> CoreSchema:
        """
        We return a pydantic_core.CoreSchema that behaves in the following ways:

        * ints will be parsed as `ObjectId` instances with the int as the id
        * `ObjectId` instances will be parsed as `ObjectId` instances without any changes
        * Nothing else will pass validation
        * Serialization will always return just an int
        """
        def validate_from_str(value: str) -> ObjectId:
            if not ObjectId.is_valid(value):
                raise ValueError("Invalid ObjectId")
            return ObjectId(value)

        return core_schema.union_schema([
            # check if it's an instance first before doing any further work
            core_schema.is_instance_schema(ObjectId),
            core_schema.no_info_plain_validator_function(validate_from_str),
        ], serialization=core_schema.to_string_ser_schema())

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema: CoreSchema, handler) -> dict[str, Any]:
        # Use the handler to get the base schema, then update it
        json_schema = handler(field_schema)
        json_schema.update(type="string")
        return json_schema

class Product(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str}
    )
    
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    cost_price: float = Field(..., gt=0, description="Cost price of the product")
    selling_price: float = Field(..., gt=0, description="Selling price of the product")
    category: str

class Sale(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str}
    )
    
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    product_id: str
    product_name: str
    quantity: int = Field(..., gt=0)
    unit_price: float = Field(..., gt=0)
    cost_price: float = Field(..., gt=0)
    salesperson_id: str
    salesperson_name: str
    commission_rate: float = Field(default=0.10, ge=0, le=1)  # 10% default
    sale_date: datetime = Field(default_factory=datetime.now)

class SalesCalculation(BaseModel):
    sale_id: str
    product_name: str
    quantity: int
    unit_price: float
    total_sales: float
    cost_price: float
    total_cost: float
    gross_profit: float
    commission_rate: float
    commission_amount: float
    net_profit: float
    profit_margin: float

class SalespersonSummary(BaseModel):
    salesperson_id: str
    salesperson_name: str
    total_sales: float
    total_commission: float
    total_gross_profit: float
    sales_count: int
    
class CreateSaleRequest(BaseModel):
    product_id: str
    quantity: int = Field(..., gt=0)
    salesperson_id: str
    salesperson_name: str
    commission_rate: Optional[float] = Field(default=None, ge=0, le=1)